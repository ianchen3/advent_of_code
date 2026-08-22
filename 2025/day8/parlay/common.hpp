#ifndef COMMON_HPP
#define COMMON_HPP

#include <atomic>
#include <cstdint>
#include <istream>
#include <type_traits>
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
  uint64_t w;

  Distance() = default;
  constexpr Distance(uint64_t i, uint64_t j, uint64_t dist)
      : w((i & 0x3FF) | ((j & 0x3FF) << 10) | (dist << 20)) {}

  constexpr uint64_t i() const { return w & 0x3FF; }
  constexpr uint64_t j() const { return (w >> 10) & 0x3FF; }
  constexpr uint64_t dist() const { return w >> 20; }

  auto operator<=>(const Distance& other) const = default;
  bool operator==(const Distance& other) const = default;

  static constexpr Distance Infty() { return {0, 0, 1ULL << 43}; }
};

static_assert(sizeof(Distance) == 8);
static_assert(std::is_trivially_copyable_v<Distance>);
static_assert(std::atomic<Distance>::is_always_lock_free);

using SOLVER = uint64_t (*)(const std::vector<Point3D>&);

#endif
