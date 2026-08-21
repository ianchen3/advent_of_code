/*
 * ConcurrentUnionFind.hpp
 *
 *  Created on: 06.06.2026
 *      Author: Ian Chen (ianchen3@illinois.edu)
 *  source: https://github.com/Ladybug-Memory/icebug/blob/main/include/networkit/structures/ConcurrentUnionFind.hpp
 */

#ifndef CONCURRENT_UNION_FIND_HPP_
#define CONCURRENT_UNION_FIND_HPP_

#include <atomic>
#include <vector>

/**
 * Concurrent union find implementation with path halving,
 * immediate parent optimization, compression by rank.
 * We use a (sign) bit to distinguish roots.
 *
 * By default, we guarantee weak-consistency ordering (not causal).
 * This follows the plain-write optimization specified below.
 * A template option is provided to use release-acquire ordering.
 *
 * Optimizations are based off of:
 *
 * Alistarh, Dan, Alexander Fedorov, and Nikita Koval.
 * In search of the fastest concurrent union-find algorithm.
 * arXiv preprint arXiv:1911.06347 (2019).
 * https://doi.org/10.48550/arXiv.1911.06347
 */
class ConcurrentUnionFind {
 private:
  static constexpr auto LoadOrder = std::memory_order_relaxed;
  static constexpr auto StoreOrder = std::memory_order_release;

  using element = int32_t;
  std::vector<std::atomic<element>> parent;

 public:
  /**
   * Create a new set representation with not more than @p max_element elements.
   * Initially every element is in its own set.
   * @param max_element maximum number of elements
   */
  ConcurrentUnionFind(uint32_t max_element) : parent(max_element) {
    for (uint32_t i = 0; i < max_element; ++i)
      parent[i].store(-1, std::memory_order_relaxed);
  }

  uint32_t find(uint32_t i) {
    while (1) {
      element p = parent[i].load(LoadOrder);
      if (p < 0 && (p = parent[i].load(std::memory_order_acquire)) < 0) return i;

      // path halving
      element gp = parent[p].load(LoadOrder);
      if (gp < 0 && (gp = parent[p].load(std::memory_order_acquire)) < 0) return p;

      parent[i].store((element)gp, std::memory_order_relaxed);
      i = gp;
    }
  }

  bool merge(uint32_t u, uint32_t v) {

    element pu = parent[u].load(std::memory_order_relaxed);
    element pv = parent[v].load(std::memory_order_relaxed);

    // immediate parent check
    if (pu == pv && pu >= 0) {
      return false;
    }

    while (1) {
      element root_u = static_cast<element>(find(u));
      element root_v = static_cast<element>(find(v));

      if (root_u == root_v) {
        return false;
      }

      // both elements should be roots
      element val_u = parent[root_u].load(std::memory_order_acquire);
      element val_v = parent[root_v].load(std::memory_order_acquire);
      if (val_u >= 0 || val_v >= 0) {
        continue;
      }

      // merge into larger rank (more negative)
      if (val_u > val_v || (val_u == val_v && root_u < root_v)) {
        std::swap(root_u, root_v);
        std::swap(val_u, val_v);
      }

      element expected = val_v;
      constexpr auto rlx = std::memory_order_relaxed;
      if (parent[root_v].compare_exchange_weak(expected, root_u, StoreOrder, rlx)) {
        // increment rank
        if (val_u == val_v) {
          element expected_rank = val_u;
          while (expected_rank < 0 &&
                 !parent[root_u].compare_exchange_weak(expected_rank, expected_rank - 1, rlx, rlx)) {
          }
        }
        return true;
      }
    }
  }
};

#endif
