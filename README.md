# Mini-Courier Planner (Python)

Design & Analysis of Algorithms (ETCCDA302) - Capstone Assignment, K.R. Mangalam University.

A prototype courier planner that, given parcels and a road network, decides
**which parcels go first**, **which parcels fit in the vehicle**, **the shortest
path to each customer** and **a complete delivery route**.

| Task | Algorithm | File | Complexity |
|---|---|---|---|
| Parcel priority | Merge Sort (priority, then deadline) | `sorting.py` | O(n log n) |
| Vehicle loading | 0/1 Knapsack, Dynamic Programming | `knapsack.py` | O(n*W) |
| Shortest paths | Dijkstra (min-heap) | `dijkstra.py` | O((V+E) log V) |
| Delivery route | Nearest Neighbour TSP approximation | `tsp.py` | O(k (V+E) log V) |

## Setup
Requires Python 3.8+.  The charts, diagrams and code screenshots need two extra packages (matplotlib, pygments):

    pip install -r requirements.txt

## How to run

| Command | What it does |
|---|---|
| `python main.py` | Full pipeline on the sample data (15 kg vehicle) |
| `python main.py --capacity 20` | Same, with a different vehicle capacity |
| `python main.py --csv path/to/new.csv` | Run on an unseen dataset (same columns) |
| `python main.py --all-customers` | Route through every customer instead of only selected parcels |
| `python main.py --no-table` | Hide the DP table |
| `python sorting.py` / `knapsack.py` / `dijkstra.py` / `tsp.py` / `graph.py` | Run one algorithm on its own |
| `python tests.py` | Correctness checks (9 checks, all should say PASS) |
| `python performance.py` | Runtime tables + charts (saved to `screenshots/`) |
| `python make_screenshots.py` | Regenerates every screenshot image automatically |

CSV format (`data/parcels.csv`): `id,weight,value,priority,deadline,destination`
- `priority`: 1 = most urgent, deadline: `HH:MM` (24 h), destination: a customer node of the graph (A-E).

## Sample result
    Sorted:    P3, P1, P2, P5, P4
    Selected:  P3, P2, P5   (15 kg, profit 150)
    Route:     Warehouse -> B -> C -> E -> Warehouse   = 22 km
    (optimal route is 21 km, Nearest Neighbour is 1.05x - an approximation)

## Folder structure
    Mini-Courier-Planner/
    |-- data/parcels.csv
    |-- sorting.py  knapsack.py  graph.py  dijkstra.py  tsp.py
    |-- performance.py  tests.py  main.py  make_screenshots.py
    |-- performance_results.csv
    |-- screenshots/      (outputs, graph/route diagrams, runtime charts)
    |-- report/           (Final report)
    |-- README.md  requirements.txt

## Notes / limitations
- The road graph is not complete, so distances between stops (and the way home) come from Dijkstra.
- Nearest Neighbour is a heuristic and may be longer than optimal (see `tsp.py`, brute-force check).
- The route minimises distance only; deadlines are used for sorting and are not enforced as time windows.
- Knapsack is pseudo-polynomial: it is fast for small integer capacities but grows with W.
