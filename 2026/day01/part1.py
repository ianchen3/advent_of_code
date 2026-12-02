from collections import Counter
from functools import reduce


def main():
    with open("input.in") as f:
        heavy = Counter(int(x) for x in f.readlines()).most_common(3)
        print(reduce(lambda x, y: x * y[0], heavy, initial=1))


if __name__ == "__main__":
    main()
