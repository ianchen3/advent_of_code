#ifndef COMMON_HPP
#define COMMON_HPP

#include <cstdint>
#include <istream>
#include <vector>

struct Point3D {
  uint32_t x, y, z;
  uint64_t SqDistance(Point3D other) const {
    int64_t dx = static_cast<int64_t>(x) - static_cast<int64_t>(other.x);
    int64_t dy = static_cast<int64_t>(y) - static_cast<int64_t>(other.y);
    int64_t dz = static_cast<int64_t>(z) - static_cast<int64_t>(other.z);
    return static_cast<uint64_t>(dx * dx + dy * dy + dz * dz);
  }
};

inline std::istream& operator>>(std::istream& is, Point3D& p) {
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

struct Distance {
  uint64_t i : 10;  // n=1000
  uint64_t j : 10;  // n=1000
  uint64_t dist : 44;

  Distance(size_t i, size_t j, uint64_t dist) : dist(dist), i(i), j(j) {}
  Distance() = default;

  uint64_t raw() const { return i + (j << 10) + (dist << 20); };
  static Distance from_raw(uint64_t raw) { return Distance(raw & 0x3FF, (raw >> 10) & 0x3FF, raw >> 20); }

  auto operator<=>(const Distance& other) const { return raw() <=> other.raw(); };
  bool operator==(const Distance& other) const = default;
  bool operator!=(const Distance& other) const = default;

  static inline Distance Infty() { return Distance(0, 0, 1ULL << 43); }
};

using SOLVER = uint64_t (*)(const std::vector<Point3D>&);

#endif
