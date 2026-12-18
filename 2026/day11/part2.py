from dataclasses import dataclass


@dataclass
class Instruction:
    weight: int
    bias: int
    lower: int | None
    upper: int | None

    @staticmethod
    def parse(line: str) -> Instruction:
        tokens = line.split(" ")
        lower, upper = None, None
        if len(tokens) == 9 and tokens[7] == "<":
            upper = int(tokens[8])
        if len(tokens) == 9 and tokens[7] == ">":
            lower = int(tokens[8])

        if tokens[2] == "acc":
            weight = 1
            bias = int(tokens[4]) * (-1 if tokens[3] == "-" else 1)
        elif tokens[4] == "acc":
            weight = -1 if tokens[3] == "-" else 1
            bias = int(tokens[2])
        else:
            assert False  # type checking

        return Instruction(weight, bias, lower, upper)


@dataclass
class Interval:
    lower: int  # closed
    upper: int  # closed

    def __add__(self, other: int) -> Interval:
        return Interval(self.lower + other, self.upper + other)

    def __mul__(self, other: int) -> Interval:
        return Interval(self.lower * other, self.upper * other) if other > 0 else Interval(self.upper * other, self.lower * other)

    def clamp(self, lower: int | None, upper: int | None) -> Interval | None:
        newlower = max(self.lower, lower + 1) if lower is not None else self.lower
        newupper = min(self.upper, upper - 1) if upper is not None else self.upper
        return None if newupper < newlower else Interval(newlower, newupper)

    def revclamp(self, lower: int | None, upper: int | None) -> Interval | None:
        newlower = max(self.lower, upper) if upper is not None else self.lower
        newupper = min(self.upper, lower) if lower is not None else self.upper
        return None if newupper < newlower else Interval(newlower, newupper)

    def solve(self, inst: Instruction) -> list[Interval]:
        if inst.lower is None and inst.upper is None:
            return [(self + -inst.bias) * inst.weight]

        interval_then = ((self + -inst.bias) * inst.weight).clamp(inst.lower, inst.upper)
        interval_else = self.revclamp(inst.lower, inst.upper)
        return [x for x in (interval_then, interval_else) if x is not None]


@dataclass
class Intervals:
    intervals: list[Interval]

    def solve(self, inst: Instruction):
        ## transform possible solutions
        intervals = [x for interval in self.intervals for x in interval.solve(inst)]

        ## compact for runtime
        events = [event for interval in intervals for event in [(interval.upper, 1), (interval.lower - 1, -1)]]
        events.sort(reverse=True)

        newintervals = []
        weight, curupper = 0, None
        for (tick, diff) in events:
            weight += diff
            if weight == 0:
                assert curupper is not None
                newintervals.append(Interval(tick + 1, curupper))
                curupper = None
            elif curupper is None:
                curupper = tick

        self.intervals = newintervals


def main():
    with open("input.in") as f:
        program = [line.strip() for line in f.readlines()]

    instructions = [Instruction.parse(line) for line in program]
    solutions = Intervals([Interval(2026, 2026)])
    for inst in reversed(instructions):
        solutions.solve(inst)

    print(sum(x.upper - x.lower + 1 for x in solutions.intervals))


if __name__ == "__main__":
    main()
