#include "boruvkas.hpp"
#include "uf.hpp"

#include <utility>
#include <parlay/parallel.h>
#include <parlay/primitives.h>
#include <parlay/random.h>
#include <parlay/sequence.h>
#include <parlay/slice.h>
#include <parlay/utilities.h>
#include <parlay/internal/integer_sort.h>
#include "common.hpp"
#include "parlay/internal/group_by.h"

template<typename Range>
auto find_component_neighbors(const std::vector<Point3D>& points, Range&& labels) {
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
  return parlay::reduce_by_index(edges, points.size(),
                                 parlay::monoid([&](auto d1, auto d2) { return std::min(d1, d2); }, Distance::Infty()));
}

uint64_t solve_boruvka_implicit(const std::vector<Point3D>& points) {
  ConcurrentUnionFind uf(points.size());
  Distance ans = Distance(0, 0, 0);

  size_t ncomps = points.size();
  auto labels = parlay::tabulate(points.size(), [](size_t x) { return x; });

  while (ncomps > 1) {
    for (auto edge : find_component_neighbors(points, labels)) {
      if (edge != Distance::Infty()) {
        ncomps -= uf.merge(edge.i, edge.j);
        ans = std::max(ans, edge);
      }
    }
    parlay::parallel_for(0, points.size(), [&](size_t i) { labels[i] = uf.find(i); });
  }

  return static_cast<uint64_t>(points[ans.i].x) * static_cast<uint64_t>(points[ans.j].x);
}
