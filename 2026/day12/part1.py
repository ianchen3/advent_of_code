import heapq
from collections import defaultdict
from dataclasses import dataclass, field, astuple


@dataclass(order=True)
class Item:
    dist: int
    pos: complex = field(compare=False)


def inbounds(pos, N):
    return pos.real.is_integer() and pos.imag.is_integer() and 0 <= pos.real < N and 0 <= pos.imag < N


def calculate_costs(costs, rooms):
    N = len(next(iter(rooms.values())))  # each room is a N x N
    boundary = {
        p: side
        for i in range(N)
        for p, side in [(i - 0.5j, 0.5j), (i + (N - 0.5) * 1j, -0.5j), (-0.5 + i * 1j, 0.5), (N - 0.5 + i * 1j, -0.5)]
    }

    newcosts = defaultdict(dict)
    for room_id, room in rooms.items():
        for side in [0.5, 0.5j, -0.5, -0.5j]:
            visited = set()
            pq = [Item(0, pos) for pos in boundary if inbounds(pos + side, N)]  # dist, tiebreak, position
            heapq.heapify(pq)

            while pq:
                dist, pos = astuple(heapq.heappop(pq))
                if pos in visited: continue
                visited.add(pos)

                if pos in boundary:
                    delta = side - boundary[pos]
                    if delta in newcosts[room_id, side]:
                        newcosts[room_id, side][delta] = min(dist, newcosts[room_id, side][delta])
                    else:
                        newcosts[room_id, side][delta] = dist

                for side2 in [0.5, 0.5j, -0.5, -0.5j]:
                    if not inbounds(pos + side2, N): continue
                    for delta, cost in costs[room[int((pos + side2).real)][int((pos + side2).imag)], side2].items():
                        if cost == -1: continue
                        heapq.heappush(pq, Item(dist + cost, pos + delta))

    return newcosts


def main():
    with open("sample.in") as f:
        lines = [line.split("\n\n") for line in f.read().strip().split("\n\n\n")]
    recursive = {key[6]: r1.split("\n") for (key, r1, _) in lines}
    mundane = {key[6]: r2.split("\n") for (key, _, r2) in lines}

    # (room, side) -> {change position -> cost}
    costs = {
        (room, side): {
            delta: 1 if room == '.' else -1
            for delta in (0.5 + 0.5j, 0.5 - 0.5j, -0.5 + 0.5j, -0.5 - 0.5j, 1, -1, 1j, -1j) if abs(delta - side) == 0.5
        }
        for room in ('#', '.')
        for side in (0.5j, -0.5j, 0.5, -0.5)
    }

    ## base case: calculate costs for each room
    costs = calculate_costs(costs, mundane)

    ## calculate it for each level
    for _ in range(9):
        costs = calculate_costs(costs, recursive)

    print(costs[("T", 0.5j)][1j] - 1)


if __name__ == "__main__":
    main()
