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

Intel(R) Core(TM) Ultra 7 155H (22 threads).
Compiled with gcc 15.2.1 on C++23.

```console
Benchmark 1: ./build/main kruskal_seq < data.in
  Time (mean ± σ):      75.5 ms ±   3.3 ms    [User: 68.9 ms, System: 6.1 ms]
  Range (min … max):    70.1 ms …  85.7 ms    39 runs

Benchmark 2: ./build/main kruskal_seq_parlay < data.in
  Time (mean ± σ):      25.9 ms ±   2.2 ms    [User: 16.9 ms, System: 10.3 ms]
  Range (min … max):    20.2 ms …  31.0 ms    98 runs

Benchmark 3: ./build/main kruskal_par < data.in
  Time (mean ± σ):      18.8 ms ±   1.6 ms    [User: 52.4 ms, System: 57.7 ms]
  Range (min … max):    15.5 ms …  24.7 ms    132 runs

Benchmark 4: ./build/main boruvka_implicit < data.in
  Time (mean ± σ):       5.4 ms ±   0.5 ms    [User: 20.9 ms, System: 4.8 ms]
  Range (min … max):     4.5 ms …   7.9 ms    374 runs

Benchmark 5: ./build/main boruvka_explicit < data.in
  Time (mean ± σ):      26.3 ms ±   1.8 ms    [User: 105.6 ms, System: 92.7 ms]
  Range (min … max):    22.5 ms …  30.6 ms    107 runs

Summary
  ./build/main boruvka_implicit < data.in ran
    3.51 ± 0.43 times faster than ./build/main kruskal_par < data.in
    4.83 ± 0.59 times faster than ./build/main kruskal_seq_parlay < data.in
    4.89 ± 0.54 times faster than ./build/main boruvka_explicit < data.in
   14.05 ± 1.37 times faster than ./build/main kruskal_seq < data.in
```

We see that the fastest implementation is to use parallel Boruvkas, avoiding any explicit instantiation of the edgelist.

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

The explicit form of Boruvkas is the standard form of Boruvkas.
Each round, we contract at least n/2 edges, rebuild the edgelist, and recurse.

We can do a quite a bit better here, by only computing the edges implicitly.
Namely, we find the nearest neighbor by a scan over all n-1 other nodes.
This is no longer work efficient, as it costs $ O(n^2 \log n) $ work, rather than $ O(n^2) $ from the traditional Boruvkas, but is much faster.

# Notes

## Edge Representation

We require 10 bits to store each endpoint of an edge, and this thus gives us 44 bits to store the squared distance.
By storing this distance in the most significant bit, then a simple comparison allows us to sort.
In particular, this pattern is very nice and can allow for SIMD.

## Reduce By Index

Within `parlay::internal::collect_reduce`, there are two paths, based on whether there are few or many buckets.
If there are few buckets, counting sort is used.
If there are many buckets, radix sort is used.

The relevance here is that the radix sort is not streaming based, requiring multiple passes through the data.
Knowing this, on delayed sequences, avoid using this method when there are many buckets.

## Concurrent Union Find

This was code that I wrote for the [icebug](https://github.com/Ladybug-Memory/icebug/) library, a fork of NetworKit.
Simple is faster, is the saying, and it does seem to hold!

# Resources

- [notes on parallel MST](https://www.cs.cmu.edu/afs/cs/academic/class/15210-f11/www/lectures/all.pdf)
- [inspiration for profiling](https://youtu.be/UJ_W0O3sFnY)
- [perf](https://perfwiki.github.io/main/)
- [strace](https://strace.io/)
- [hyperfine](https://github.com/sharkdp/hyperfine)
