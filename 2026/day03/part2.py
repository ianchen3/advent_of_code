from itertools import combinations


def issquare(x1, y1, x3, y3, trees):
    dx, dy = (x3 - x1) / 2, (y3 - y1) / 2
    x2, y2 = x1 + dx + dy, y1 + dy - dx
    x4, y4 = x1 + dx - dy, y1 + dy + dx
    return (x2, y2) in trees and (x4, y4) in trees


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
    print(squares // 2)


if __name__ == "__main__":
    main()
