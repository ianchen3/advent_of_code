from collections import Counter
from functools import reduce


def main():
    with open("input.in") as f:
        counts = list(Counter(int(x) for x in f.readlines()).most_common())
    counts.sort(key=lambda x: x[1])
    print(reduce(lambda x, y: x * y[0], counts[:3], initial=1))


if __name__ == "__main__":
    main()
