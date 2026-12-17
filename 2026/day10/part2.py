import itertools as it
import math
from collections import deque

STEPS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def distances(grid, src):
    dist, queue = {}, deque([(src, 0)])
    while queue:
        (i, j), d = queue.pop()
        if (i, j) not in dist:
            dist[(i, j)] = d
            queue.extendleft(((i + di, j + dj), d + 1) for (di, dj) in STEPS if grid[i + di][j + dj] != '#')
    return dist


def inv_reachable(graph, terminals):
    pruned = [{} for _ in graph]
    for l in reversed(range(len(graph))):
        for cur, edges in graph[l].items():
            alive = [(new, step) for (new, step) in edges if new in pruned[l + 1]] if l + 1 < len(graph) else []
            if alive or terminals.get(l) == cur: pruned[l][cur] = alive
    return pruned


def solve(grid):
    adjacencies, tgts, dists = [], [], []
    srcs = [(i, j) for i, line in enumerate(grid) for j, c in enumerate(line) if c == "@"]

    for src in srcs:
        states = distances(grid, src)
        tgts.append(next((i, j) for (i, j) in states if grid[i][j] == "S"))
        dists.append(distances(grid, tgts[-1]))
        adjacencies.append({
            ((i, j), (di, dj)): (i + di, j + dj) if grid[i + di][j + dj] != '#' else (i, j)
            for (i, j) in states
            for (di, dj) in STEPS
        })

    L = max(dist[src] for src, dist in zip(srcs, dists))
    while True:
        graph = [{0: [(0, step) for step in STEPS]} for _ in range(L)] + [{0: []}]  # trivial graph
        terminals = {l: 0 for l in range(L + 1)}
        for (src, tgt, adj, dist) in zip(srcs, tgts, adjacencies, dists):
            [start] = graph[0]
            newgraph, current, newterminals = [], {(start, src): graph[0][start]}, {}

            for l in range(L + 1):
                graphlevel, newcurrent = {}, {}
                for (node, pos), edges in current.items():
                    if dist[pos] > L - l: continue
                    graphlevel[(node, pos)] = [((newnode, adj[(pos, step)]), step) for (newnode, step) in edges]
                    for (newnode, step) in edges:
                        newcurrent[(newnode, adj[(pos, step)])] = graph[l + 1][newnode]

                if (terminals.get(l), tgt) in graphlevel: newterminals[l] = (terminals[l], tgt)
                newgraph.append(graphlevel)
                current = newcurrent

            terminals = newterminals
            graph = inv_reachable(newgraph, terminals)
            if not terminals: break
        if terminals: return min(terminals)
        L = math.ceil(L * 1.1)


def main():
    with open("input.in") as f:
        grids = f.read().strip().split("\n\n")
    sols = [solve([line.strip() for line in grid.split("\n")]) for grid in grids]
    print(math.prod(sols))


if __name__ == "__main__":
    main()
