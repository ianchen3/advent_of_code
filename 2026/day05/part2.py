import itertools as it
from typing import Protocol
from dataclasses import dataclass


@dataclass
class Append:
    num: int

    def __call__(self, x: int) -> int:
        return x * 10 + self.num


@dataclass
class Mul:
    num: int

    def __call__(self, x: int) -> int:
        return x * self.num


@dataclass
class Div:
    num: int

    def __call__(self, x: int) -> int:
        return x // self.num


@dataclass
class Replace:
    start: int
    end: int

    def __call__(self, x: int) -> int:
        return int(str(x).replace(str(self.start), str(self.end)))


@dataclass
class Octal:

    def __call__(self, x: int) -> int:
        return int(oct(x)[2:])


@dataclass
class Backspace:

    def __call__(self, x: int) -> int:
        return x // 10


class Button(Protocol):

    def __call__(self, x: int) -> int:
        ...


def create(button: str) -> Button:
    button = button[1:-1]
    if button == "oct":
        return Octal()
    elif button == "bksp":
        return Backspace()
    elif "->" in button:
        return Replace(*[int(x) for x in button.split("->")])
    elif "/" in button:
        return Div(int(button[1]))
    elif "*" in button:
        return Mul(int(button[1]))
    else:
        return Append(int(button))


def main():
    with open("input.in") as f:
        buttons = [create(button) for button in f.read().strip().split(" ")]

    reachable = {0}
    while True:
        toadd = set()
        for button, num in it.product(buttons, reachable):
            if (new := button(num)) < 10_000 and new not in reachable:
                toadd.add(new)
        reachable.update(toadd)
        if not toadd:
            break

    print(sum(reachable))


if __name__ == "__main__":
    main()
