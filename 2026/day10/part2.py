import itertools as it
import math
from collections import deque

STEPS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def reachable(grid, src):
    visited = set()
    queue = deque([src])

    while queue:
        i, j = queue.pop()
        if (i, j) in visited: continue

        visited.add((i, j))
        queue.extendleft((i + di, j + dj) for (di, dj) in STEPS if grid[i + di][j + dj] != '#')

    return visited


def inv_reachable(graph, target):
    L, dst = target
    pruned = [{} for _ in graph]
    if dst in graph[L]: pruned[L][dst] = []

    for l in reversed(range(L)):
        for cur, edges in graph[l].items():
            alive = [(new, step) for (new, step) in edges if new in pruned[l + 1]]
            if alive: pruned[l][cur] = alive

    return pruned


def solve(grid):
    adjacencies, dsts = [], []
    srcs = [(i, j) for i, line in enumerate(grid) for j, c in enumerate(line) if c == "@"]

    for src in srcs:
        states = reachable(grid, src)
        dsts.append(next((i, j) for (i, j) in states if grid[i][j] == "S"))
        adjacencies.append({
            ((i, j), (di, dj)): (i + di, j + dj) if grid[i + di][j + dj] != '#' else (i, j)
            for (i, j) in states
            for (di, dj) in STEPS
        })

    for L in it.count(1):
        graph = [{0: [(0, step) for step in STEPS]} for _ in range(L)] + [{0: []}]  # trivial graph with one state
        for (src, dst, adj) in zip(srcs, dsts, adjacencies):
            [start], [end] = graph[0], graph[L]
            newgraph, current = [], {(start, src): graph[0][start]}

            for l in range(L + 1):
                newcurrent, graphlevel = {}, {}
                for (node, pos), edges in current.items():
                    graphlevel[(node, pos)] = [((newnode, adj[(pos, step)]), step) for (newnode, step) in edges]
                    for (newnode, step) in edges:
                        newcurrent[(newnode, adj[(pos, step)])] = graph[l + 1][newnode]
                newgraph.append(graphlevel)
                current = newcurrent

            graph = inv_reachable(newgraph, (L, (end, dst)))
            if not graph[0]: break
        if graph[L]: return L

    assert False  # for type checking


def main():
    with open("sample.in") as f:
        grids = f.read().strip().split("\n\n")
    sols = [solve([line.strip() for line in grid.split("\n")]) for grid in grids]
    print(math.prod(sols))


if __name__ == "__main__":
    main()
