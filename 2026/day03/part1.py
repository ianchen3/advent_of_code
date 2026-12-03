from itertools import combinations


def issquare(x1, y1, x3, y3, trees):
    return (x1, y3) in trees and (x3, y1) in trees and (x3 - x1) == (y3 - y1)


def main():
    with open("input.in") as f:
        lines = f.readlines()

    trees = {
        (i, j) for i, line in enumerate(lines) for j, c in enumerate(line) if c == "#"
    }

    squares = sum(
        1
        for (x1, y1), (x3, y3) in combinations(trees, 2)
        if issquare(x1, y1, x3, y3, trees)
    )
    print(squares)


if __name__ == "__main__":
    main()
