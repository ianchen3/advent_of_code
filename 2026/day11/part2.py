def solve_equation(after, a, op, b) -> int:
    before = None
    if a == "acc" and op == "+":
        # after = before + b
        before = after - int(b)
    if a == "acc" and op == "-":
        # after = before - b
        before = after + int(b)
    if b == "acc" and op == "+":
        # after = a + before
        before = after - int(a)
    if b == "acc" and op == "-":
        # after = a - before
        before = int(a) - after

    # print(f"{after} = {a if a != "acc" else before} {op} {b if b != "acc" else before}")
    assert before is not None
    return before


def solve(program, pc, acc) -> set[int]:
    """ Return the set of all inputs that can lead to acc *after* program[pc]. """
    tokens = program[pc].split()

    ## case 0: there is no if
    if "if" not in program[pc]:
        new_acc = solve_equation(acc, *tokens[2:5])
        if pc == 0:
            return {new_acc}
        else:
            return solve(program, pc - 1, new_acc)

    ## case 1: there is an if and '>'
    cmp = int(tokens[-1])
    valid = set()

    if tokens[-2] == ">":
        ## take the 'False' branch
        if acc <= cmp:
            if pc == 0:
                valid.add(acc)
            else:
                valid.update(solve(program, pc - 1, acc))

        ## take the 'True' branch
        new_acc = solve_equation(acc, *tokens[2:5])
        if new_acc > cmp:
            if pc == 0:
                valid.add(new_acc)
            else:
                valid.update(solve(program, pc - 1, new_acc))
    elif tokens[-2] == "<":
        ## take the 'False' branch
        if acc >= cmp:
            if pc == 0:
                valid.add(acc)
            else:
                valid.update(solve(program, pc - 1, acc))

        ## take the 'True' branch
        new_acc = solve_equation(acc, *tokens[2:5])
        if new_acc < cmp:
            if pc == 0:
                valid.add(new_acc)
            else:
                valid.update(solve(program, pc - 1, new_acc))

    return valid


def main():
    with open("input.in") as f:
        program = [line.strip() for line in f.readlines()]

    program = program[-80:]
    print(len(solve(program, len(program) - 1, 2026)))


if __name__ == "__main__":
    main()
