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
Letting $$ T(n) = O(n^2) + T(n/2) $$ be the work, this is an $$ O(n^2) $$ algorithm.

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

---

# Resources

- [notes on parallel MST](https://www.cs.cmu.edu/afs/cs/academic/class/15210-f11/www/lectures/all.pdf)
- [inspiration for profiling](https://youtu.be/UJ_W0O3sFnY)
- [perf](https://perfwiki.github.io/main/)
- [strace](https://strace.io/)
- [hyperfine](https://github.com/sharkdp/hyperfine)
