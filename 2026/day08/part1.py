import itertools as it


def main():
    with open("input.in") as f:
        lines = f.readlines()

    seed = lines[0].strip().split(" ")[1]
    start = int(lines[1].strip().split(" ")[-1])
    length = int(lines[2].strip().split(" ")[-1])

    seed += seed[0]
    for N in it.count(2):
        seed += seed[2 * N - 2:N - 2:-1]
        if len(seed) >= start + length:
            break

    print(seed[start - 1:start + length - 1])


if __name__ == "__main__":
    main()
