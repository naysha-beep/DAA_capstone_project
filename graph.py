"""graph.py - Delivery network for the Mini-Courier Planner.

The network is an undirected weighted graph stored as an adjacency dictionary:
    graph[u][v] = distance in km between u and v
"Warehouse" is the start and end of every trip; A..E are customer addresses.
"""

WAREHOUSE = "Warehouse"

graph = {
    "Warehouse": {"A": 4, "B": 6, "C": 7},
    "A": {"Warehouse": 4, "B": 3, "D": 5},
    "B": {"Warehouse": 6, "A": 3, "C": 2, "E": 4},
    "C": {"Warehouse": 7, "B": 2, "D": 3},
    "D": {"A": 5, "C": 3, "E": 1},
    "E": {"B": 4, "D": 1},
}


def validate_graph(g):
    """Check that every edge exists in both directions with the same weight
    and that no weight is negative (Dijkstra needs non-negative weights)."""
    for u, nbrs in g.items():
        for v, w in nbrs.items():
            if w < 0:
                raise ValueError(f"Negative edge {u}-{v}")
            if v not in g or g[v].get(u) != w:
                raise ValueError(f"Edge {u}-{v} is not symmetric")
    return True


def print_graph(g):
    print("Delivery graph (adjacency list, distances in km):")
    for u, nbrs in g.items():
        print(f"  {u:<10} -> " + ", ".join(f"{v}({w})" for v, w in nbrs.items()))


if __name__ == "__main__":
    validate_graph(graph)
    print("Graph Created Successfully\n")
    print_graph(graph)
