#include "boruvkas.hpp"
#include "common.hpp"
#include "uf.hpp"

#include <algorithm>
#include <atomic>
#include <utility>

#include <parlay/parallel.h>
#include <parlay/primitives.h>
#include <parlay/sequence.h>
#include <parlay/utilities.h>

namespace {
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

  auto out = parlay::tabulate<std::atomic<uint64_t>>(points.size(), [](size_t) { return Distance::Infty().raw(); });
  parlay::parallel_for(0, points.size(),
                       [&](size_t i) { parlay::write_min(&out[labels[i]], best[i].raw(), std::less<uint64_t>()); });
  return parlay::tabulate(points.size(),
                          [&out](size_t i) { return Distance::from_raw(out[i].load(std::memory_order_relaxed)); });
}

template<typename Range>
auto find_component_neighbors_explicit(const parlay::sequence<Distance>& edges, Range&& labels, size_t ncomps) {
  auto best = parlay::tabulate<std::atomic<uint64_t>>(ncomps, [](size_t) { return Distance::Infty().raw(); });
  parlay::parallel_for(0, 2 * edges.size(), [&](size_t i) {
    auto& e = edges[i / 2];
    parlay::write_min(&best[labels[(i & 1) ? e.j : e.i]], e.raw(), std::less<uint64_t>());
  });
  return parlay::tabulate(
      ncomps, [&best](size_t idx) { return Distance::from_raw(best[idx].load(std::memory_order_relaxed)); });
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

    size_t nkeys = ncomps * (ncomps - 1) / 2;
    auto dense = parlay::tabulate<std::atomic<uint64_t>>(nkeys, [](size_t) { return Distance::Infty().raw(); });
    parlay::parallel_for(0, edges.size(), [&](size_t idx) {
      auto edge = edges[idx];
      auto [i, j] = std::minmax(labels[edge.i], labels[edge.j]);
      if (i != j) parlay::write_min(&dense[j * (j - 1) / 2 + i], edge.raw(), std::less<uint64_t>());
    });
    edges = parlay::tabulate(
        nkeys, [&dense](size_t idx) { return Distance::from_raw(dense[idx].load(std::memory_order_relaxed)); });
  }

  return static_cast<uint64_t>(points[ans.i].x) * static_cast<uint64_t>(points[ans.j].x);
}
