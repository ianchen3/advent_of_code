import itertools as it

import networkx as nx


def main():
    with open("input.in") as f:
        lines = f.readlines()

    nodes = [tuple(map(int, line.strip().split(","))) for line in lines]
    edges = [
        (u, v, sum((x1 - x2) * (x1 - x2) for x1, x2 in zip(u, v)))
        for u, v in list(it.combinations(nodes, 2))
    ]

    # print(max(max(*u, *v) for u, v, w in edges))
    # print(max(w for u, v, w in edges))
    # return

    # graph = nx.Graph()
    # graph.add_nodes_from(nodes)

    # edges.sort(key=lambda x: x[2])
    # num_components = len(nodes)

    # for u, v, w in edges:
    #     graph.add_edge(u, v, weight=w)
    #     num_cc = len(list(nx.connected_components(graph)))

    #     if num_cc == 1:
    #         print(u, v, u[0] * v[0])
    #         break
    #     elif num_cc == num_components:
    #         graph.remove_edge(u, v)
    #     else:
    #         print(u, v, w)

    #     num_components = num_cc

    # mst1 = graph

    graph = nx.Graph()
    graph.add_nodes_from(nodes)
    graph.add_weighted_edges_from(edges)
    mst2 = nx.minimum_spanning_tree(graph)

    u, v, w = max((e for e in mst2.edges(data=True)), key=lambda e: e[2]["weight"])
    print(u[0] * v[0])

    w_star = max(d["weight"] for _, _, d in mst2.edges(data=True))
    print(sum(1 for _, _, w in edges if w == w_star))
    print(len(nodes), len(set(nodes)))


if __name__ == "__main__":
    main()
