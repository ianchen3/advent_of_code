def main():
    with open("input.in") as f:
        lines = f.readlines()

    seed = lines[0].strip().split(" ")[1]
    start = int(lines[1].strip().split(" ")[-1]) - 1
    length = int(lines[2].strip().split(" ")[-1])

    offset = 100_000_000_000_000
    stop = start + length + offset
    N_max = int((stop * 2)**0.5) + 1

    position = len(seed)
    seed += seed[0]
    for N in range(2, N_max + 1):
        if position < 2 * N_max:
            buffer = seed[2 * N - 2:N - 2:-1]
            seed += buffer
        position += N - 2

    string = seed[2 * N_max - 4:N_max - 4:-1] + seed[2 * N_max - 3:N_max - 3:-1]
    print(string[start + offset - position:start + offset + length - position])


if __name__ == "__main__":
    main()
