import itertools as it
import functools as ft


def num_escapes(grid, N):
    starts = [
        (next(i for i in range(N) if grid[i][0] == "."), 0),
        (N - 1, next(j for j in range(N) if grid[N - 1][j] == ".")),
        (N - 1, next(j for j in range(N) if grid[N - 1][j] == ".")),
        (0, next(j for j in range(N) if grid[0][j] == ".")),
    ]

    counts = []
    for (i, j) in starts:
        stack = [(i, j)]
        visited = set()
        exits = set()

        while stack:
            (i, j) = stack.pop()
            visited.add((i, j))

            for (di, dj) in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                i1, j1 = i + di, j + dj
                if 0 <= i1 < N and 0 <= j1 < N:
                    if grid[i1][j1] == "." and (i1, j1) not in visited:
                        stack.append((i1, j1))
                else:
                    exits.add((i, j))
        counts.append((len(exits) - 1) > 0)
    return counts


def main():
    with open("input.in") as f:
        lines = [line.split("\n\n") for line in f.read().strip().split("\n\n\n")]
    recursive = {key[6]: r1.split("\n") for (key, r1, _) in lines}
    mundane = {key[6]: r2.split("\n") for (key, _, r2) in lines}

    N = len(recursive["T"][0])  # each room is a N x N

    ## for each mundane, see how many entrances/exits it can go to
    escapes = {room: num_escapes(grid, N) for room, grid in mundane.items()}

    # for room in mundane:
    #     print(room, escapes[room])

    ## just to straightforward memo-ization?
    ## each state: [(i1, j1), (i2, j2), .., (ih, jh)] up to the height
    ##      walk in terms of the top-most layer
    ##      start from the bottom-layer? but then we need to still encode all starts
    ##      maybe, there is a numeric pattern that we can extrapolate

    ## question: how many ways are there to enter the expanded grid
    ## i.e. consider the set of mundane rooms after expanding just the left; what is in this set
    for room in recursive:
        start = {line[0] for line in recursive[room]}
        for _ in range(0):
            add = set()
            for s in start:
                add.update(line[0] for line in recursive[s])
            start.update(add)
        print(room, sum(num_escapes(mundane[r], N)[0] for r in start))
    ## or more precisely, calculate it recursively

    @ft.cache
    def count_left(room, level):
        if level == 0:
            return escapes[room][0]  # only the ones with > 0 ways to go
        return sum(count_left(line[0], level - 1) for line in recursive[room])

    print(count_left("T", 8).bit_length())

    ## and then, maybe if we go 2 steps, many of them die
    ## but this seems suspect; 2^30 is already quite a large number (but feasible)


if __name__ == "__main__":
    main()
