#ifndef KRUSKALS_HPP
#define KRUSKALS_HPP

#include <cstdint>
#include <vector>

#include "common.hpp"

uint64_t solve_kruskal_seq(const std::vector<Point3D>& points);
uint64_t solve_kruskal_seq_parlay(const std::vector<Point3D>& points);
uint64_t solve_kruskal_par(const std::vector<Point3D>& points);

#endif
