#include <cstdint>
#include <iostream>
#include <vector>
#include <format>

#ifdef KRUSKAL_SEQ
#include <algorithm>
#endif

#include <parlay/parallel.h>
#include <parlay/primitives.h>
#include <parlay/sequence.h>

struct Point3D {
  uint32_t x, y, z;
  uint64_t SqDistance(Point3D other) const {
    int64_t dx = static_cast<int64_t>(x) - static_cast<int64_t>(other.x);
    int64_t dy = static_cast<int64_t>(y) - static_cast<int64_t>(other.y);
    int64_t dz = static_cast<int64_t>(z) - static_cast<int64_t>(other.z);
    return static_cast<uint64_t>(dx * dx + dy * dy + dz * dz);
  }
};

std::istream& operator>>(std::istream& is, Point3D& p) {
  char comma;
  is >> p.x >> comma >> p.y >> comma >> p.z;
  return is;
}

template<>
struct std::formatter<Point3D> : std::formatter<std::string> {
  auto format(const Point3D& p, std::format_context& ctx) const {
    return std::formatter<std::string>::format(std::format("Point({},{},{})", p.x, p.y, p.z), ctx);
  }
};

int find(std::vector<int>& uf, int u) {
  int root = u;
  while (uf[root] >= 0)
    root = uf[root];
  while (u != root) {
    int parent = uf[u];
    uf[u] = root;
    u = parent;
  }
  return root;
}

bool merge(std::vector<int>& uf, int u, int v) {
  int ru = find(uf, u), rv = find(uf, v);
  if (ru == rv) return false;
  if (ru > rv) std::swap(ru, rv);  // u stores size as negative
  uf[ru] += uf[rv];
  uf[rv] = ru;

  return true;
}

struct Distance {
  uint64_t dist : 44;
  uint64_t i : 10;  // n=1000
  uint64_t j : 10;  // n=1000

  Distance(size_t i, size_t j, uint64_t dist) : dist(dist), i(i), j(j) {}
  auto operator<=>(const Distance& other) { return dist <=> other.dist; };
};

#ifdef KRUSKAL_SEQ
using EdgeSeq = std::vector<Distance>;
#else
using EdgeSeq = parlay::sequence<Distance>;
#endif

uint64_t solve(std::vector<Point3D> points) {
  EdgeSeq dists;
  dists.reserve((points.size() * points.size() - 1) / 2);
  for (size_t i = 0; i < points.size(); ++i)
    for (size_t j = i + 1; j < points.size(); ++j)
      dists.push_back(Distance(i, j, points[i].SqDistance(points[j])));

#ifdef KRUSKAL_SEQ
  std::sort(dists.begin(), dists.end());
#else
  parlay::integer_sort_inplace(dists, [](Distance d) { return d.dist; });
#endif

  std::vector<int> uf(points.size(), -1);
  int edges = 0;
  for (auto dist : dists)
    if ((edges += merge(uf, dist.i, dist.j)) == points.size() - 1)
      return static_cast<uint64_t>(points[dist.i].x) * static_cast<uint64_t>(points[dist.j].x);
  return -1;
}

int main() {
  std::vector<Point3D> points;
  Point3D point;

  while (std::cin >> point)
    points.push_back(point);

  uint64_t sol = solve(points);
  std::cout << std::format("Part 2 solution is: {}\n", sol);
}
