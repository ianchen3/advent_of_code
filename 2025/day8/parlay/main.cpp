#include <cstdlib>
#include <format>
#include <iostream>
#include <string_view>
#include <vector>

#include "boruvkas.hpp"
#include "common.hpp"
#include "kruskals.hpp"

namespace {

struct Entry {
  std::string_view name;
  SOLVER fn;
};

constexpr Entry kSolvers[] = {
    {"kruskal_seq", solve_kruskal_seq},           {"kruskal_seq_parlay", solve_kruskal_seq_parlay},
    {"kruskal_par", solve_kruskal_par},           {"boruvka_implicit", solve_boruvka_implicit},
    {"boruvka_explicit", solve_boruvka_explicit},
};

SOLVER find_solver(std::string_view name) {
  for (const auto& e : kSolvers)
    if (e.name == name) return e.fn;
  return nullptr;
}

}  // namespace

int main(int argc, char** argv) {
  std::string_view name = argc > 1 ? argv[1] : kSolvers[0].name;
  int reps = argc > 2 ? std::atoi(argv[2]) : 1;

  SOLVER solve = find_solver(name);
  if (solve == nullptr) {
    std::cerr << std::format("usage: {} [solver] [reps]\nunknown solver '{}'; available:\n", argv[0], name);
    for (const auto& e : kSolvers)
      std::cerr << std::format("  {}\n", e.name);
    return 2;
  }

  std::vector<Point3D> points;
  Point3D point;

  while (std::cin >> point)
    points.push_back(point);

  uint64_t sol = 0;
  for (int i = 0; i < reps; ++i)
    sol = solve(points);
  std::cout << std::format("Part 2 solution is: {}\n", sol);
}
