"""performance.py - Runtime measurements and charts (Phase 4).

Run:  python performance.py          (saves charts in screenshots/ and a CSV of timings)

Every algorithm is timed on several input sizes (small -> large) with
time.perf_counter(); the median of a few repeats is reported to reduce noise.
"""
import csv
import os
import random
import statistics
import time

from sorting import merge_sort
from knapsack import knapsack
from dijkstra import dijkstra
from tsp import nearest_neighbor

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")


# ----------------------------------------------------------------- data generators
def random_parcels(n, seed=0):
    rng = random.Random(seed)
    letters = "ABCDE"
    return [{
        "id": f"P{i + 1}",
        "weight": rng.randint(1, 15),
        "value": rng.randint(10, 200),
        "priority": rng.randint(1, 3),
        "deadline": f"{rng.randint(8, 18):02d}:{rng.choice(['00', '30'])}",
        "destination": rng.choice(letters),
    } for i in range(n)]


def random_graph(v, seed=0):
    """Connected undirected graph: 'Warehouse' + (v-1) customers, about 3*v edges."""
    rng = random.Random(seed)
    nodes = ["Warehouse"] + [f"N{i}" for i in range(1, v)]
    g = {n: {} for n in nodes}

    def add(a, b):
        w = rng.randint(1, 20)
        g[a][b] = w
        g[b][a] = w

    for i in range(1, v):                      # random spanning tree -> connected
        add(nodes[i], nodes[rng.randrange(i)])
    for _ in range(2 * v):                     # extra roads
        a, b = rng.sample(nodes, 2) if v > 1 else (nodes[0], nodes[0])
        if a != b and b not in g[a]:
            add(a, b)
    return g


# ----------------------------------------------------------------- timing helper
def timeit(fn, repeats=5):
    runs = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        runs.append(time.perf_counter() - t0)
    return statistics.median(runs)


def run_benchmarks():
    rows = []   # (algorithm, input size, seconds)

    for n in [100, 500, 1000, 5000, 10000, 20000]:
        ps = random_parcels(n, seed=1)
        rows.append(("Merge Sort", n, timeit(lambda: merge_sort(ps))))
        rows.append(("Python sorted() [reference]", n,
                     timeit(lambda: sorted(ps, key=lambda p: (p["priority"], p["deadline"])))))

    for n in [10, 50, 100, 200, 500, 1000]:
        ps = random_parcels(n, seed=2)
        rows.append(("Knapsack DP (W=200)", n, timeit(lambda: knapsack(ps, 200))))

    for v in [10, 50, 100, 500, 1000, 2000]:
        g = random_graph(v, seed=3)
        rows.append(("Dijkstra", v, timeit(lambda: dijkstra(g, "Warehouse"))))

    for k in [5, 10, 25, 50, 100, 200]:
        g = random_graph(2 * k, seed=4)
        stops = [n for n in g if n != "Warehouse"][:k]
        rows.append(("Nearest Neighbour TSP", k, timeit(lambda: nearest_neighbor(g, "Warehouse", stops), 2)))
    return rows


# ----------------------------------------------------------------- charts
def make_charts(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(OUT_DIR, exist_ok=True)
    algos = {}
    for name, size, sec in rows:
        algos.setdefault(name, []).append((size, sec * 1000))      # milliseconds

    xlabels = {"Merge Sort": "number of parcels (n)",
               "Python sorted() [reference]": "number of parcels (n)",
               "Knapsack DP (W=200)": "number of parcels (n), capacity 200",
               "Dijkstra": "number of nodes (V), about 3V edges",
               "Nearest Neighbour TSP": "number of stops (k)"}
    files = {"Merge Sort": "runtime_sorting.png", "Knapsack DP (W=200)": "runtime_knapsack.png",
             "Dijkstra": "runtime_dijkstra.png", "Nearest Neighbour TSP": "runtime_tsp.png"}
    colors = {"Merge Sort": "#1f77b4", "Knapsack DP (W=200)": "#2ca02c",
              "Dijkstra": "#ff7f0e", "Nearest Neighbour TSP": "#d62728"}

    # one chart per algorithm
    for name, fname in files.items():
        fig, ax = plt.subplots(figsize=(6, 4))
        pts = algos[name]
        ax.plot(*zip(*pts), marker="o", color=colors[name], label=name)
        if name == "Merge Sort":
            ax.plot(*zip(*algos["Python sorted() [reference]"]), marker="s", ls="--",
                    color="gray", label="Python sorted() (reference)")
        ax.set_title(f"{name}: runtime vs input size")
        ax.set_xlabel(xlabels[name]); ax.set_ylabel("time (ms)")
        ax.grid(alpha=.3); ax.legend()
        fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, fname), dpi=150); plt.close(fig)

    # 2x2 growth overview
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.5))
    for ax, (name, fname) in zip(axs.flat, files.items()):
        pts = algos[name]
        ax.plot(*zip(*pts), marker="o", color=colors[name])
        ax.set_title(name); ax.set_xlabel(xlabels[name]); ax.set_ylabel("time (ms)")
        ax.grid(alpha=.3)
    fig.suptitle("Mini-Courier Planner: runtime growth of each step", fontsize=13)
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "runtime_growth.png"), dpi=150); plt.close(fig)

    # comparison of major steps: small vs large dataset (bar, log scale)
    small = {"Merge Sort": 100, "Knapsack DP (W=200)": 100, "Dijkstra": 100, "Nearest Neighbour TSP": 10}
    large = {"Merge Sort": 10000, "Knapsack DP (W=200)": 1000, "Dijkstra": 2000, "Nearest Neighbour TSP": 200}
    names = list(small)
    pick = lambda n, s: next(t for sz, t in algos[n] if sz == s)
    s_vals = [pick(n, small[n]) for n in names]
    l_vals = [pick(n, large[n]) for n in names]
    fig, ax = plt.subplots(figsize=(9, 5))
    xs = range(len(names)); bw = 0.38
    b1 = ax.bar([x - bw / 2 for x in xs], s_vals, bw, label="small input", color="#7fb3d5")
    b2 = ax.bar([x + bw / 2 for x in xs], l_vals, bw, label="large input", color="#c0392b")
    ax.set_yscale("log"); ax.set_ylabel("time (ms, log scale)")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{n}\n({small[n]} vs {large[n]})" for n in names], fontsize=9)
    ax.set_title("Runtime of the major steps: small vs large dataset")
    for b in list(b1) + list(b2):
        ax.annotate(f"{b.get_height():.2f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8)
    ax.legend(); ax.grid(axis="y", alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "runtime_comparison.png"), dpi=150); plt.close(fig)


def print_table(rows):
    print(f"\n{'Algorithm':<30}{'Input size':>12}{'Time (ms)':>14}")
    print("-" * 56)
    for name, size, sec in rows:
        print(f"{name:<30}{size:>12}{sec * 1000:>14.3f}")


def main():
    rows = run_benchmarks()
    print_table(rows)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "performance_results.csv"),
              "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algorithm", "input_size", "time_ms"])
        for name, size, sec in rows:
            w.writerow([name, size, round(sec * 1000, 4)])
    make_charts(rows)
    print("\nCharts saved in:", OUT_DIR)


if __name__ == "__main__":
    main()
