from itertools import pairwise


def solve(instr):
    n = len(instr)
    return next(i for i in range(1, n + 1) if all(x == y for j in range(i) for (x, y) in pairwise(
        instr[k] for k in range(j, n, i) if instr[k] != "?")))


def main():
    with open("input.in") as f:
        lines = f.readlines()
    print(solve("".join(line.strip() for line in lines)))


if __name__ == "__main__":
    main()
