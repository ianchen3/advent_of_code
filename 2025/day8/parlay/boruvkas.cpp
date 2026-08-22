#include "boruvkas.hpp"
#include "common.hpp"
#include "uf.hpp"

#include <algorithm>
#include <utility>

#include <parlay/parallel.h>
#include <parlay/primitives.h>
#include <parlay/sequence.h>
#include <parlay/utilities.h>
#include <parlay/internal/group_by.h>

namespace {
const auto MIN_DIST = parlay::monoid([](auto d1, auto d2) { return std::min(d1, d2); }, Distance::Infty());

template<typename Range>
auto find_component_neighbors_implicit(const std::vector<Point3D>& points, Range&& labels) {
  auto best = parlay::tabulate(points.size(), [&](size_t u) {
    auto label = labels[u];
    auto point = points[u];
    Distance dist = Distance::Infty();
    uint64_t other;

    for (size_t v = 0; v < points.size(); ++v)
      if (label != labels[v] && (other = point.SqDistance(points[v])) < dist.dist) dist = Distance(u, v, other);
    return dist;
  });

  auto edges = parlay::delayed_tabulate(points.size(), [&](size_t i) { return std::make_pair(labels[i], best[i]); });
  return parlay::reduce_by_index(edges, points.size(), MIN_DIST);
}

template<typename Range>
auto find_component_neighbors_explicit(const parlay::sequence<Distance>& edges, Range&& labels, size_t ncomps) {
  auto dup = parlay::delayed_tabulate(2 * edges.size(), [&](size_t i) {
    auto& e = edges[i / 2];
    size_t u = (i & 1) ? e.j : e.i;
    return std::make_pair(labels[u], e);
  });
  return parlay::reduce_by_index(dup, ncomps, MIN_DIST);
}
}  // namespace

uint64_t solve_boruvka_implicit(const std::vector<Point3D>& points) {
  ConcurrentUnionFind uf(points.size());
  Distance ans = Distance(0, 0, 0);

  size_t ncomps = points.size();
  auto labels = parlay::tabulate(points.size(), [](size_t x) { return x; });

  while (ncomps > 1) {
    for (auto edge : find_component_neighbors_implicit(points, labels)) {
      if (edge != Distance::Infty()) {
        ncomps -= uf.merge(edge.i, edge.j);
        ans = std::max(ans, edge);
      }
    }
    parlay::parallel_for(0, points.size(), [&](size_t i) { labels[i] = uf.find(i); });
  }

  return static_cast<uint64_t>(points[ans.i].x) * static_cast<uint64_t>(points[ans.j].x);
}

uint64_t solve_boruvka_explicit(const std::vector<Point3D>& points) {
  Distance ans(0, 0, 0);
  auto labels = parlay::tabulate(points.size(), [](size_t x) { return x; });
  auto edges = parlay::flatten(parlay::tabulate(points.size(), [&points](size_t i) {
    return parlay::tabulate(points.size() - 1 - i,
                            [&](size_t j) { return Distance(i, i + j + 1, points[i].SqDistance(points[i + j + 1])); });
  }));

  size_t ncomps = points.size();
  while (true) {
    ConcurrentUnionFind uf(ncomps);
    auto nbrs = find_component_neighbors_explicit(edges, labels, ncomps);
    size_t old_ncomps = ncomps;

    for (auto edge : nbrs) {
      uf.merge(labels[edge.i], labels[edge.j]);
      ans = std::max(ans, edge);
    }

    auto [map, new_ncomps] = parlay::scan(
        parlay::delayed_tabulate(old_ncomps, [&](size_t i) { return static_cast<size_t>(uf.find(i) == i); }));
    parlay::parallel_for(0, points.size(), [&](size_t i) { labels[i] = map[uf.find(labels[i])]; });

    if ((ncomps = new_ncomps) == 1) break;

    auto seq = parlay::delayed_tabulate(edges.size(), [&](size_t idx) {
      auto edge = edges[idx];
      auto [i, j] = std::minmax(labels[edge.i], labels[edge.j]);
      return (i == j) ? std::make_pair(size_t{0}, Distance::Infty())  // infty never chosen as min
                      : std::make_pair(j * (j - 1) / 2 + i, edge);
    });
    edges = parlay::reduce_by_index(seq, ncomps * (ncomps - 1) / 2, MIN_DIST);
  }

  return static_cast<uint64_t>(points[ans.i].x) * static_cast<uint64_t>(points[ans.j].x);
}
