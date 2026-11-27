"""dijkstra.py - Shortest paths from one source (non-negative edge weights).

Time  : O((V + E) log V) with a binary heap      Space : O(V + E)
"""
import heapq
from graph import graph, WAREHOUSE


def dijkstra(g, source):
    """Return (dist, prev): shortest distance to every node and the
    predecessor map used to rebuild the actual paths."""
    dist = {node: float("inf") for node in g}
    prev = {node: None for node in g}
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:                 # stale heap entry, a shorter path was found
            continue
        for v, w in g[u].items():
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def shortest_path(prev, source, target):
    """Rebuild the node sequence source -> target from the predecessor map."""
    path, node = [], target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path if path and path[0] == source else []


if __name__ == "__main__":
    dist, prev = dijkstra(graph, WAREHOUSE)
    print("\nShortest Paths from", WAREHOUSE, "\n")
    for node in graph:
        if node == WAREHOUSE:
            continue
        print(f"{WAREHOUSE} -> {node} = {dist[node]} km   via "
              + " -> ".join(shortest_path(prev, WAREHOUSE, node)))
