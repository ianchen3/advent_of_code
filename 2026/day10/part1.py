import math
from collections import deque


def bfs(i, j, dsts, walls):
    visited = {(i, j)}
    queue = deque([((i, j), 0)])
    while True:
        (i, j), dist = queue.pop()
        if (i, j) in dsts:
            return dist

        for (di, dj) in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            if (i + di, j + dj) not in visited and (i + di, j + dj) not in walls:
                queue.appendleft(((i + di, j + dj), dist + 1))
                visited.add((i + di, j + dj))


def main():
    with open("input.in") as f:
        grids = f.read().strip().split("\n\n")

    sols = []
    for grid in grids:
        srcs, dsts, walls = set(), set(), set()
        lines = grid.split("\n")
        for i, line in enumerate(lines):
            for j, c in enumerate(line.strip()):
                if c == "#":
                    walls.add((i, j))
                elif c == "@":
                    srcs.add((i, j))
                elif c == "S":
                    dsts.add((i, j))

        sol = sum(bfs(i, j, dsts, walls) for (i, j) in srcs)
        sols.append(sol)

    print(math.prod(sols))


if __name__ == "__main__":
    main()
