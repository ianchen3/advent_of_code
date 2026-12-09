import itertools as it


def bound(r, c, R, C):
    return 0 <= r < R and 0 <= c < C


def deduce1(grid, R, C, r, c):
    directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    pairs = [((-1, 0), (1, 0)), ((0, -1), (0, 1)), ((1, 0), (0, 1)), ((1, 0), (0, -1)), ((-1, 0), (0, 1)), ((-1, 0), (0, -1))]
    traces = ["|", "-", "F", "7", "L", "J"]

    for trace, pair in zip(traces, pairs):
        if all(bound(r + di, c + dj, R, C) and grid[r + di][c + dj] != "#" for (di, dj) in pair) and \
            all((di, dj) in pair or not bound(r + di, c + dj, R, C) or grid[r + di][c + dj] == "#" for (di, dj) in directions):
            grid[r][c] = trace


def deduce2(grid, R, C, r, c):
    valid = {(-1, 0): "F7", (0, 1): "7J", (1, 0): "LJ", (0, -1): "FL"}

    nbrs = [grid[r + di][c + dj] for di, dj in valid if bound(r + di, c + dj, R, C)]
    unknowns = [i for i, c in enumerate(nbrs) if c == "."]

    valid_sols = 0
    for guess in it.product("|-FJL7", repeat=len(unknowns)):
        # TODO: fixme, this has to be grid
        guess_nbrs = nbrs.copy()
        for i, g in zip(unknowns, guess):
            guess_nbrs[i] = g

        if all(bound(r + di, c + dj, R, C) and grid[r + di][c + dj] in v for (di, dj), v in valid.items()):
            valid_sols += 1

    print(valid_sols)
    if valid_sols != 1:
        return

    pairs = [((-1, 0), (1, 0)), ((0, -1), (0, 1)), ((1, 0), (0, 1)), ((1, 0), (0, -1)), ((-1, 0), (0, 1)), ((-1, 0), (0, -1))]
    traces = ["|", "-", "F", "7", "L", "J"]

    for trace, pair in zip(traces, pairs):
        if all(bound(r + di, c + dj, R, C) and grid[r + di][c + dj] in (valid[(di, dj)] + ".") for (di, dj) in pair):
            grid[r][c] = trace


def main():
    with open("sample.in") as f:
        grid = [list(line.strip()) for line in f.readlines()]

    R, C = len(grid), len(grid[0])
    for r, c in it.product(range(R), range(C)):
        if grid[r][c] == ".":
            deduce1(grid, R, C, r, c)

    # for _ in range(3):
    #     for r, c in it.product(range(4), range(C)):
    #         if grid[r][c] == ".":
    #             deduce2(grid, R, C, r, c)
    deduce2(grid, R, C, 0, 1)

    print(*["".join(line) for line in grid], sep="\n")


if __name__ == "__main__":
    main()
