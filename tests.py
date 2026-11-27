"""tests.py - Correctness evidence (Phase 4). Run:  python tests.py"""
import itertools
import random

from graph import graph, WAREHOUSE, validate_graph
from sorting import merge_sort, load_parcels
from knapsack import knapsack
from dijkstra import dijkstra
from tsp import nearest_neighbor, brute_force_tsp
from performance import random_parcels, random_graph


def brute_force_knapsack(parcels, cap):
    best = 0
    for r in range(len(parcels) + 1):
        for combo in itertools.combinations(parcels, r):
            if sum(p["weight"] for p in combo) <= cap:
                best = max(best, sum(p["value"] for p in combo))
    return best


def bellman_ford(g, src):
    d = {n: float("inf") for n in g}
    d[src] = 0
    for _ in range(len(g) - 1):
        for u in g:
            for v, w in g[u].items():
                d[v] = min(d[v], d[u] + w)
    return d


def check(name, ok):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def main():
    random.seed(7)
    results = []

    validate_graph(graph)
    results.append(check("Graph is symmetric with non-negative weights", True))

    # 1. Merge sort vs Python's sorted(), many random lists (incl. duplicates)
    ok = True
    for n in [0, 1, 2, 5, 50, 500]:
        ps = random_parcels(n, seed=n)
        key = lambda p: (p["priority"], p["deadline"])
        ok &= merge_sort(ps) == sorted(ps, key=key)      # sorted() is stable too
    results.append(check("Merge sort equals sorted() (and is stable) on 6 sizes", ok))

    ps = load_parcels()
    results.append(check("Sample sort order is P3,P1,P2,P5,P4",
                         [p["id"] for p in merge_sort(ps)] == ["P3", "P1", "P2", "P5", "P4"]))

    # 2. Knapsack vs brute force on 200 random small instances
    ok = True
    for _ in range(200):
        ps = random_parcels(random.randint(1, 10), seed=random.randint(0, 10**6))
        cap = random.randint(5, 40)
        _, sel, val, wt = knapsack(ps, cap)
        ok &= (val == brute_force_knapsack(ps, cap) and wt <= cap
               and val == sum(p["value"] for p in sel))
    results.append(check("Knapsack optimal vs brute force (200 random cases)", ok))
    _, sel, val, wt = knapsack(merge_sort(ps := load_parcels()), 15)
    results.append(check("Sample knapsack: value 150, weight <= 15",
                         val == 150 and wt <= 15))

    # 3. Dijkstra vs Bellman-Ford on random graphs
    ok = True
    for seed in range(20):
        g = random_graph(30, seed=seed)
        ok &= dijkstra(g, "Warehouse")[0] == bellman_ford(g, "Warehouse")
    results.append(check("Dijkstra equals Bellman-Ford on 20 random graphs", ok))
    d = dijkstra(graph, WAREHOUSE)[0]
    results.append(check("Sample distances A=4 B=6 C=7 D=9 E=10",
                         [d[x] for x in "ABCDE"] == [4, 6, 7, 9, 10]))

    # 4. Nearest neighbour: valid tour, never shorter than optimal
    ok = True
    for seed in range(15):
        g = random_graph(8, seed=seed)
        tg = [n for n in g if n != "Warehouse"][:6]
        route, total, _ = nearest_neighbor(g, "Warehouse", tg)
        _, best = brute_force_tsp(g, "Warehouse", tg)
        ok &= (set(route[1:-1]) == set(tg) and route[0] == route[-1] == "Warehouse"
               and total >= best)
    results.append(check("NN tour visits every stop, returns home, >= optimal (15 graphs)", ok))
    route, total, _ = nearest_neighbor(graph, WAREHOUSE)
    results.append(check("Sample full-graph NN tour = 23 km (optimal 22 km)",
                         total == 23 and brute_force_tsp(graph, WAREHOUSE)[1] == 22))

    print(f"\n{sum(results)}/{len(results)} checks passed")
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
