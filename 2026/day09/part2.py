import itertools as it
import z3


def bound(r, c, R, C):
    return 0 <= r < R and 0 <= c < C


def main():
    shapes = "|-F7LJ#"
    with open("input.in") as f:
        grid = [list(line.strip()) for line in f.readlines()]

    R, C = len(grid), len(grid[0])

    solver = z3.Solver()
    Vars = {}
    for i, j in it.product(range(R), range(C)):
        # create the variables for i, j
        for s in shapes:
            Vars[(i, j, s)] = z3.Bool(str((i, j, s)))

        # exactly one is true
        solver.add(z3.Or(z3.And(z3.Not(Vars[(i, j, s1)]) if s1 != s else Vars[(i, j, s1)] for s1 in shapes) for s in shapes))

    # constraint 1: fix the variables from the input
    for i, j in it.product(range(R), range(C)):
        if grid[i][j] != "#":
            solver.add(Vars[(i, j, "#")] == False)
        if grid[i][j] != ".":
            for s in shapes:
                solver.add(Vars[(i, j, s)] == (s == grid[i][j]))

    directions = {(-1, 0): "|JL", (0, 1): "-FL", (1, 0): "|7F", (0, -1): "-J7"}
    shapes = {
        "|": ([(-1, 0), (1, 0)], [(0, 1), (0, -1)]),
        "-": ([(0, 1), (0, -1)], [(-1, 0), (1, 0)]),
        "F": ([(1, 0), (0, 1)], [(-1, 0), (0, -1)]),
        "7": ([(1, 0), (0, -1)], [(-1, 0), (0, 1)]),
        "J": ([(-1, 0), (0, -1)], [(1, 0), (0, 1)]),
        "L": ([(-1, 0), (0, 1)], [(1, 0), (0, -1)]),
    }

    for i, j in it.product(range(R), range(C)):
        for s, (yes, no) in shapes.items():
            # constraint 2: each of the connections must have reciprocal
            if not all(bound(i + di, j + dj, R, C) for (di, dj) in yes):
                solver.add(Vars[(i, j, s)] == False)
            else:
                for di, dj in yes:
                    v = z3.Or(Vars[(i + di, j + dj, v)] for v in directions[(-di, -dj)])
                    solver.add(z3.Implies(Vars[(i, j, s)], v))

            # constraint 3: each of the non-connections must not have reciprocal
            for di, dj in no:
                if not bound(i + di, j + dj, R, C):
                    continue
                v = z3.Or(Vars[(i + di, j + dj, v)] for v in list(shapes.keys()) + ["#"] if v not in directions[(-di, -dj)])
                solver.add(z3.Implies(Vars[(i, j, s)], v))

    # constraint 4: using the subtour elimination for Z3
    start = next((i, j) for i in range(R) for j in range(C) if grid[i][j] != "#")
    ranks = {(i, j): z3.Int(str((i, j))) for i in range(R) for j in range(C) if grid[i][j] != "#"}
    solver.add(ranks[start] == len(ranks))
    for i, j in it.product(range(R), range(C)):
        if (i, j) == start or grid[i][j] == "#":
            continue

        for s, (yes, _) in shapes.items():
            if not all(bound(i + di, j + dj, R, C) and grid[i + di][j + dj] != "#" for (di, dj) in yes):
                continue
            v = z3.Or(ranks[(i, j)] < ranks[(i + di, j + dj)] for (di, dj) in yes)
            solver.add(z3.Implies(Vars[(i, j, s)], v))

    solver.check()
    m = solver.model()
    for (i, j, s), var in Vars.items():
        if z3.is_true(m.eval(var, model_completion=True)):
            grid[i][j] = s

    print(*["".join(line) for line in grid], sep="\n")

    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    time = sum(costs[grid[i][j]] * (1 + i + 1000 * j) for i in range(R) for j in range(C) if grid[i][j] in costs)
    print(time)


if __name__ == "__main__":
    main()
