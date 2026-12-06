from collections import defaultdict, deque


def main():
    adj = defaultdict(list)
    with open("input.in") as f:
        for line in f.readlines():
            src, dst = line.strip().split("-")
            src, dst = int(src), [int(x) for x in dst.split(",")]

            # adding undirected edges
            for v in dst:
                adj[src].append(v)
                adj[v].append(src)

    # middle is the last node visited in a BFS from corners
    queue = deque(v for v, nbr in adj.items() if len(nbr) == 2)
    visited = set()
    lastvisited = None
    while queue:
        v = queue.pop()
        if v in visited:
            continue

        visited.add(v)
        lastvisited = v

        for nbr in adj[v]:
            queue.appendleft(nbr)

    print(lastvisited)


if __name__ == "__main__":
    main()
