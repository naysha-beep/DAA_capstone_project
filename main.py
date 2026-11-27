"""main.py - Mini-Courier Planner: runs the whole pipeline end to end.

Pipeline:  parcels.csv -> Merge Sort -> 0/1 Knapsack -> Dijkstra -> Nearest Neighbour TSP

Usage:
    python main.py                       # sample data, 15 kg vehicle
    python main.py --capacity 20         # different vehicle capacity
    python main.py --csv other.csv       # unseen dataset (same columns)
    python main.py --all-customers       # route through every customer, not only selected parcels
    python main.py --no-table            # hide the DP table
"""
import argparse

from graph import graph, WAREHOUSE, validate_graph, print_graph
from sorting import load_parcels, merge_sort, print_parcels, DEFAULT_CSV
from knapsack import knapsack, print_dp_table
from dijkstra import dijkstra, shortest_path
from tsp import nearest_neighbor, expand_route, brute_force_tsp


def banner(text):
    print("\n" + "=" * 64 + f"\n{text}\n" + "=" * 64)


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--csv", default=DEFAULT_CSV, help="parcel CSV file")
    ap.add_argument("--capacity", type=int, default=15, help="vehicle capacity in kg")
    ap.add_argument("--all-customers", action="store_true",
                    help="visit every customer instead of only the selected parcels' destinations")
    ap.add_argument("--no-table", action="store_true", help="do not print the DP table")
    args = ap.parse_args()

    validate_graph(graph)
    parcels = load_parcels(args.csv)

    banner("STEP 0: Delivery graph")
    print_graph(graph)

    banner("STEP 1: Merge Sort (priority, then earliest deadline)")
    print_parcels(merge_sort(parcels), "Sorted parcels")
    ordered = merge_sort(parcels)

    banner(f"STEP 2: 0/1 Knapsack DP (vehicle capacity = {args.capacity} kg)")
    dp, selected, profit, weight = knapsack(ordered, args.capacity)
    if not args.no_table:
        print_dp_table(dp)
    print("\nSelected Parcels:", ", ".join(p["id"] for p in selected) or "none")
    print(f"Total Weight = {weight} kg / {args.capacity} kg")
    print("Total Profit =", profit)
    left = [p["id"] for p in ordered if p not in selected]
    print("Left for the next trip:", ", ".join(left) or "none")

    banner("STEP 3: Dijkstra shortest paths from the Warehouse")
    dist, prev = dijkstra(graph, WAREHOUSE)
    for node in graph:
        if node != WAREHOUSE:
            print(f"{WAREHOUSE} -> {node} = {dist[node]} km   via "
                  + " -> ".join(shortest_path(prev, WAREHOUSE, node)))

    banner("STEP 4: Nearest Neighbour TSP - delivery route")
    if args.all_customers:
        targets = [n for n in graph if n != WAREHOUSE]
    else:
        targets = sorted({p["destination"] for p in selected})
    print("Stops to visit:", ", ".join(targets) or "none")
    if not targets:
        print("Nothing to deliver.")
        return
    route, total, legs = nearest_neighbor(graph, WAREHOUSE, targets)
    print("\nDelivery Route:", " -> ".join(route))
    for a, b, km in legs:
        print(f"   {a} -> {b}: {km} km")
    print("\nRoad nodes driven:", " -> ".join(expand_route(graph, route)))
    print(f"Total Distance = {total} km")
    if len(targets) <= 8:
        best_route, best = brute_force_tsp(graph, WAREHOUSE, targets)
        print(f"Optimal route (brute force check) = {best} km via {' -> '.join(best_route)}")
        print(f"Nearest Neighbour is {total - best} km longer than optimal "
              f"({total / best:.2f}x)")

    banner("FINAL DELIVERY PLAN")
    by_stop = {p["destination"]: p for p in selected}
    for i, stop in enumerate(route[1:-1], 1):
        p = by_stop.get(stop)
        extra = f"  parcel {p['id']} (priority {p['priority']}, due {p['deadline']})" if p else ""
        print(f"  {i}. {stop}{extra}")
    print(f"  Return to {WAREHOUSE}.  Total trip = {total} km, profit = {profit}")


if __name__ == "__main__":
    main()
