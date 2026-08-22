#ifndef BORUVKAS_HPP
#define BORUVKAS_HPP

#include <cstdint>
#include <vector>

#include "common.hpp"

uint64_t solve_boruvka_explicit(const std::vector<Point3D>& points);
uint64_t solve_boruvka_implicit(const std::vector<Point3D>& points);

#endif
