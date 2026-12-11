def main():
    with open("input.in") as f:
        program = [line.strip() for line in f.readlines()]

    for i in range(len(program)):
        if "if" in program[i]:
            action, pred = program[i].split(" if ")
            program[i] = f"if {pred}: {action}"

    program.insert(0, "acc = 2026")
    program.append("print(acc)")

    exec("\n".join(program))


if __name__ == "__main__":
    main()
