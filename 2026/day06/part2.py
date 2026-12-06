from collections import defaultdict


def rel_coords(adj) -> dict[int, tuple[int, int]]:
    n = int(len(adj)**0.5)
    corner = next(v for v, nbr in adj.items() if len(nbr) == 2)

    ## for rel_coords, we will assume this side is topleft to topright
    coords = {corner: (0, 0)}
    visited = {corner}
    side = [corner]

    i = 0
    for j in range(1, n):
        u = next(v for v in adj[side[-1]] if len(adj[v]) <= 3 and v not in visited)
        side.append(u)
        visited.add(u)
        coords[u] = (0, j)

    for i in range(1, n):
        newside = []
        for j, cur in enumerate(side):
            u = next(v for v in adj[cur] if v not in visited)
            newside.append(u)
            visited.add(u)
            coords[u] = (i, j)
        side = newside

    return coords


def orient_coords(coords):
    transforms = [
        lambda p: (p[0], p[1]),
        lambda p: (p[0], -p[1]),
        lambda p: (-p[0], p[1]),
        lambda p: (-p[0], -p[1]),
        lambda p: (p[1], p[0]),
        lambda p: (p[1], -p[0]),
        lambda p: (-p[1], p[0]),
        lambda p: (-p[1], -p[0]),
    ]

    coord1 = (47, 30)
    coord2 = (29, 59)
    coord3 = (56, 35)

    # coord1 = (11, 20)
    # coord2 = (10, 22)
    # coord3 = (12, 20)

    for transform in transforms:
        x1, y1 = transform(coords[1])
        x2, y2 = transform(coords[2])
        x3, y3 = transform(coords[3])
        dx1, dy1 = x1 - coord1[0], y1 - coord1[1]
        dx2, dy2 = x2 - coord2[0], y2 - coord2[1]
        dx3, dy3 = x3 - coord3[0], y3 - coord3[1]

        if dx1 == dx2 == dx3 and dy1 == dy2 == dy3:
            T = lambda p: (transform(p)[0] - dx1, transform(p)[1] - dy1)
            return {v: T(p) for v, p in coords.items()}

    assert False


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

    coords = rel_coords(adj)
    coords = orient_coords(coords)
    print(coords[2026])


## incorrect: trying to triangulate using Manhattan not sufficient
# d1_2026 = gr_dist(adj, 1, 2026)
# d2_2026 = gr_dist(adj, 2, 2026)
# d3_2026 = gr_dist(adj, 3, 2026)
# minx, maxx = max(x for x, _ in coords) - (n - 1), min(x for x, _ in coords) + (n - 1)
# miny, maxy = max(y for y, _ in coords) - (n - 1), min(y for y, _ in coords) + (n - 1)
# for x, y in it.product(range(minx, maxx + 1), range(miny, maxy + 1)):
#     if l1_dist(x, y, *coords[0]) == d1_2026 and l1_dist(
#             x, y, *coords[1]) == d2_2026 and l1_dist(x, y, *coords[2]) == d3_2026:
#         print(x, y)

if __name__ == "__main__":
    main()
