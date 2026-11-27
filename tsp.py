"""tsp.py - Nearest Neighbour approximation for the delivery route (TSP).

The road graph is NOT complete (e.g. there is no direct E-Warehouse road), so
distances between stops are the shortest-path distances found by Dijkstra.
That also gives the missing return leg back to the warehouse.

Time  : O(k * (V + E) log V) for k stops (one Dijkstra per visited stop)
Quality: a heuristic - fast, but not guaranteed optimal.
"""
from itertools import permutations
from graph import graph, WAREHOUSE
from dijkstra import dijkstra, shortest_path


def nearest_neighbor(g, start, targets=None):
    """Greedy route that always drives to the closest unvisited stop, then home.

    targets : stops to visit (default: every node except start)
    Returns (route, total_km, legs) with legs = [(from, to, km), ...].
    """
    if targets is None:
        targets = [n for n in g if n != start]
    unvisited = set(targets) - {start}
    route, legs, total, current = [start], [], 0, start

    while unvisited:
        dist, _ = dijkstra(g, current)
        nxt = min(sorted(unvisited), key=lambda n: dist[n])   # sorted -> ties by name
        legs.append((current, nxt, dist[nxt]))
        total += dist[nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt

    dist, _ = dijkstra(g, current)                            # return to the warehouse
    legs.append((current, start, dist[start]))
    total += dist[start]
    route.append(start)
    return route, total, legs


def expand_route(g, route):
    """Turn a stop sequence into the full list of road nodes driven."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        _, prev = dijkstra(g, a)
        full.extend(shortest_path(prev, a, b)[1:])
    return full


def brute_force_tsp(g, start, targets=None):
    """Exact optimum by trying every visiting order (use only for <= 8 stops)."""
    if targets is None:
        targets = [n for n in g if n != start]
    d = {n: dijkstra(g, n)[0] for n in [start] + list(targets)}
    best_len, best_route = float("inf"), None
    for perm in permutations(targets):
        stops = [start, *perm, start]
        length = sum(d[a][b] for a, b in zip(stops, stops[1:]))
        if length < best_len:
            best_len, best_route = length, stops
    return best_route, best_len


if __name__ == "__main__":
    route, total, legs = nearest_neighbor(graph, WAREHOUSE)
    print("Delivery Route (Nearest Neighbour, all customers):")
    print(" -> ".join(route))
    for a, b, km in legs:
        print(f"   {a} -> {b}: {km} km")
    print("\nTotal Distance =", total, "km")
    print("Road nodes driven:", " -> ".join(expand_route(graph, route)))
    print("Optimal (brute force) =", brute_force_tsp(graph, WAREHOUSE)[1], "km")
