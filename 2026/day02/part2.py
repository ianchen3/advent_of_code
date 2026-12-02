import scipy.sparse as sp

from itertools import pairwise
from functools import reduce


def main():
    chars = dict(zip("roygbv", range(6)))
    transition = sp.diags_array(
        [1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5],
        offsets=[-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5],
        dtype=int,
    ).toarray()
    print(transition)

    with open("input.in") as f:
        program = "r" + f.read().strip()

    value = dict(zip("roygbv", [0, 5, 4, 3, 2, 1]))
    program = "".join(sorted(program, key=lambda x: value[x]))
    print(program)

    result = reduce(
        lambda x, y: x + transition[chars[y[0]], chars[y[1]]],
        pairwise(program),
        initial=0,
    )
    print(result)


if __name__ == "__main__":
    main()
