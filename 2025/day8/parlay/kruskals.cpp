#include "kruskals.hpp"
#include "uf.hpp"

#include <parlay/parallel.h>
#include <parlay/primitives.h>
#include <parlay/random.h>
#include <parlay/sequence.h>
#include <parlay/slice.h>
#include <parlay/utilities.h>
#include <parlay/internal/integer_sort.h>

#include <algorithm>
#include <random>
#include <ranges>

namespace {

template<typename Range>
uint64_t kruskal_sort_and_merge(const std::vector<Point3D>& points, Range&& dists, ConcurrentUnionFind& uf,
                                int& edges) {
  static_assert(parlay::is_random_access_range_v<Range>);     // random-access
  static_assert(std::ranges::output_range<Range, Distance>);  // mutable

  {
    auto scratch = parlay::internal::uninitialized_sequence<Distance>(dists.size());
    auto In = parlay::make_slice(dists);
    parlay::internal::seq_radix_sort<std::true_type, parlay::uninitialized_relocate_tag>(
        In, parlay::make_slice(scratch), In, [](Distance d) { return d.dist(); }, 44);
  }

  for (auto dist : dists)
    if ((uf.merge(dist.i(), dist.j())) && ++edges == points.size() - 1)
      return static_cast<uint64_t>(points[dist.i()].x) * static_cast<uint64_t>(points[dist.j()].x);
  return -1;
}

uint64_t solve_kruskal_par_recur_(
    const std::vector<Point3D>& points,
    parlay::slice<parlay::sequence<Distance>::iterator, parlay::sequence<Distance>::iterator> dists,
    ConcurrentUnionFind& uf, int& edges, parlay::random_generator rng) {
  if (dists.size() <= 100) return kruskal_sort_and_merge(points, dists, uf, edges);

  std::uniform_int_distribution<size_t> distr(0, dists.size() - 1);
  Distance pivot = dists[distr(rng)];  // random pivot; taking more samples could be better (as in qsort example)

  auto offsets = parlay::counting_sort_inplace(dists, 2, [&](Distance d) { return d < pivot ? 0u : 1u; });
  long left = offsets[1];

  auto val = solve_kruskal_par_recur_(points, dists.cut(0, left), uf, edges, rng);
  auto filt = parlay::filter(dists.cut(left, dists.size()), [&](Distance d) { return uf.find(d.i()) != uf.find(d.j()); });
  return (filt.size() == 0) ? val : solve_kruskal_par_recur_(points, parlay::make_slice(filt), uf, edges, rng);
}

}  // namespace

uint64_t solve_kruskal_seq(const std::vector<Point3D>& points) {
  std::vector<Distance> dists;
  dists.reserve(points.size() * (points.size() - 1) / 2);
  for (size_t i = 0; i < points.size(); ++i)
    for (size_t j = i + 1; j < points.size(); ++j)
      dists.push_back(Distance(i, j, points[i].SqDistance(points[j])));
  std::sort(dists.begin(), dists.end());

  ConcurrentUnionFind uf(points.size());
  int edges = 0;
  for (auto dist : dists)
    if ((uf.merge(dist.i(), dist.j())) && ++edges == points.size() - 1)
      return static_cast<uint64_t>(points[dist.i()].x) * static_cast<uint64_t>(points[dist.j()].x);
  return -1;
}

uint64_t solve_kruskal_seq_parlay(const std::vector<Point3D>& points) {
  std::vector<Distance> dists;
  dists.reserve(points.size() * (points.size() - 1) / 2);
  for (size_t i = 0; i < points.size(); ++i)
    for (size_t j = i + 1; j < points.size(); ++j)
      dists.push_back(Distance(i, j, points[i].SqDistance(points[j])));
  ConcurrentUnionFind uf(points.size());
  int edges = 0;
  return kruskal_sort_and_merge(points, dists, uf, edges);
}

uint64_t solve_kruskal_par(const std::vector<Point3D>& points) {
  auto dists = parlay::flatten(parlay::tabulate(points.size(), [&points](size_t i) {
    return parlay::tabulate(points.size() - 1 - i,
                            [&](size_t j) { return Distance(i, i + j + 1, points[i].SqDistance(points[i + j + 1])); });
  }));

  parlay::random_generator rng;
  ConcurrentUnionFind uf(points.size());
  int edges = 0;
  return solve_kruskal_par_recur_(points, parlay::make_slice(dists), uf, edges, rng);
}
