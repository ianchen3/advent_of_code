import itertools as it
import z3


def bound(r, c, R, C):
    return 0 <= r < R and 0 <= c < C


def main():
    with open("sample.in") as f:
        grid = [list(line.strip()) for line in f.readlines()]

    R, C = len(grid), len(grid[0])

    chars = "|-F7LJ#"
    Cells, CellVars = z3.EnumSort("Cells", chars)
    CellVars = {c: v for c, v in zip(chars, CellVars)}

    Variables = {}
    for i, j in it.product(range(R), range(C)):
        Variables[(i, j)] = z3.Const(str((i, j)), Cells)
    solver = z3.Solver()

    # constraint 1: for each non-broken trace
    for i, j in it.product(range(R), range(C)):
        if grid[i][j] != ".":
            solver.add(Variables[(i, j)] == CellVars[grid[i][j]])
        if grid[i][j] != "#":
            solver.add(Variables[(i, j)] != CellVars["#"])

    directions = {
        "|": (((-1, 0), "F|7"), ((1, 0), "|JL")),
        "-": (((0, -1), "-LF"), ((0, 1), "-J7")),
        "F": (((1, 0), "|LJ"), ((0, 1), "-7J")),
        "7": (((0, -1), "-LF"), ((1, 0), "|LJ")),
        "L": (((-1, 0), "|7F"), ((0, 1), "-7J")),
        "J": (((-1, 0), "|7F"), ((0, -1), "-FL")),
    }

    for i, j in it.product(range(R), range(C)):
        for c, pos in directions.items():
            if not all(bound(i + di, j + dj, R, C) for ((di, dj), _) in pos):
                solver.add(Variables[(i, j)] != CellVars[c])
            else:
                for (di, dj), valid in pos:
                    v = z3.Or(*[Variables[(i + di, j + dj)] == CellVars[v] for v in valid])
                    solver.add(z3.Implies(Variables[(i, j)] == CellVars[c], v))

    _, consequences = solver.consequences([], list(Variables.values()))
    for x in consequences:
        a, b = str(x.children()[1]).split(" == ")
        i, j = eval(a)
        grid[i][j] = b

    print(*["".join(line) for line in grid], sep="\n")

    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    time = sum(costs[grid[i][j]] * (1 + i + 1000 * j) for i in range(R) for j in range(C) if grid[i][j] in costs)
    print(time)


if __name__ == "__main__":
    main()
