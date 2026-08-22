# About

I wanted to learn parlaylib for parallelism, so I implemented parallel Boruvka's algorithm for MST.
It is not the most efficient way to solve this problem, but it is fun.

## Solvers

Each solution here is to compute the minimum spanning tree and find the max weight edge.

### Kruskals

Sort the edges and add incrementally.
We learn whether an edge is added to the tree using the union find structure.

### Boruvkas

For any node u, and if v is the nearest neighbor to u, then uv is in some MST.
We do this in parallel for all nodes, and then contract the graph.

#### Explicit or implicit edges

Traditional Boruvkas algorithm will maintain its list of edges.
After each round of contraction, rebuild the graph, deduplicating edges between supernodes.
Letting $ T(n) = O(n^2) + T(n/2) $ be the work, this is an $ O(n^2) $ algorithm.

This requires instantiating all 500k edges explicitly, which is undesirable.
Instead, we can have each node iterate through all neighbors in a different component.
This looses a log-factor in work.

#### Contractions

Parallel Boruvkas usually does contractions via star contraction.
This is a simple way of reducing dependencies.
Alternatively, a simple linear scan is done to propagate labels.

## Benchmarking

Using `hyperfine`, `perf`, and `strace`.
See resources.

## Results

Intel(R) Core(TM) Ultra 7 155H.
Using gcc 15.2.1 with C++23.

```console
Benchmark 1: ./build/main kruskal_seq < data.in
  Time (mean ± σ):      65.6 ms ±   2.8 ms    [User: 60.1 ms, System: 5.1 ms]
  Range (min … max):    59.0 ms …  73.6 ms    49 runs

Benchmark 2: ./build/main kruskal_seq_parlay < data.in
  Time (mean ± σ):      26.1 ms ±   2.3 ms    [User: 17.4 ms, System: 9.9 ms]
  Range (min … max):    20.0 ms …  31.6 ms    103 runs

Benchmark 3: ./build/main kruskal_par < data.in
  Time (mean ± σ):      18.5 ms ±   1.6 ms    [User: 53.9 ms, System: 58.8 ms]
  Range (min … max):    15.2 ms …  24.3 ms    134 runs

Summary
  ./build/main kruskal_par < data.in ran
    1.42 ± 0.18 times faster than ./build/main kruskal_seq_parlay < data.in
    3.55 ± 0.34 times faster than ./build/main kruskal_seq < data.in
```

### Sequential Kruskals

Here, we create and sort an explicit edgelist.
A simple optimization is to optimize our distance representation.
We need both endpoints and the distance, with the endpoints being 10 bits (as there are 1000 nodes).
That leaves 44 bits for the actual squared distance, which is sufficient.

Using the standard C++ is the slowest, but looking at the runtime, 

```console
+   98.81%     0.00%  main     main                  [.] _start
+   98.81%     0.00%  main     libc.so.6             [.] __libc_start_main@@GLIBC_2.34
+   98.81%     0.00%  main     libc.so.6             [.] __libc_start_call_main
+   98.81%     0.00%  main     main                  [.] main
+   98.77%    15.16%  main     main                  [.] solve_kruskal_seq(std::vector<Point3D, std::alloc
+   84.58%    84.55%  main     main                  [.] void std::__introsort_loop<__gnu_cxx::__normal_it
     0.08%     0.01%  main     ld-linux-x86-64.so.2  [.] _dl_lookup_symbol_x
...
```

84.6% of the time is in the standard library sort of the distances.
If we instead use a nice radix sort (as in parlay), then we get much better performance (though still dominated by the sort).

### Parallel Kruskals

We implement the [The Filter-Kruskal Minimum Spanning Tree Algorithm](https://doi.org/10.1137/1.9781611972894.5) by Osipov, Sanders, and Singler (2009).
Each round of Kruskals first partitions the (explicit) edgelist (by weight).
We find the MST using the lower half, recursively, contracting the graph.
Then, we have much fewer edges when recursing into the upper half.
This is a bit faster.

### Boruvkas

TODO

# Notes

## Bit Packing

Clang can help us output the struct layout of distance.

```cpp
#include <cstdint>
#include <cstddef>
#include <utility>

struct Distance {
  uint64_t i : 10;  // n=1000
  uint64_t j : 10;  // n=1000
  uint64_t dist : 44;

  Distance(size_t i, size_t j, uint64_t dist) : dist(dist), i(i), j(j) {}
  auto operator<=>(const Distance& other) const { return dist <=> other.dist; };
};

int main() { Distance d(1, 2, 3); }
```

so that with the `-fdump-record-layouts` flag, we see

```console
*** Dumping AST Record Layout
         0 | struct Distance
     0:0-9 |   uint64_t i
    1:2-11 |   uint64_t j
    2:4-47 |   uint64_t dist
           | [sizeof=8, dsize=8, align=8,
           |  nvsize=8, nvalign=8]
```

That is, the least significant 10 bits are for `i`, the next 10 least significant are `j`, and then we have 44 more bits for `dist`.

# Resources

- [notes on parallel MST](https://www.cs.cmu.edu/afs/cs/academic/class/15210-f11/www/lectures/all.pdf)
- [inspiration for profiling](https://youtu.be/UJ_W0O3sFnY)
- [perf](https://perfwiki.github.io/main/)
- [strace](https://strace.io/)
- [hyperfine](https://github.com/sharkdp/hyperfine)
