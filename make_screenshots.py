"""make_screenshots.py - Regenerates every screenshot for the report automatically.

Run:  python make_screenshots.py
Runs each program, renders its real console output as a terminal-style PNG
and draws the graph / route / workflow diagrams. Everything is saved in screenshots/.
"""
import os
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from graph import graph

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "screenshots")
os.makedirs(OUT, exist_ok=True)


def run(args):
    res = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True)
    return (res.stdout + res.stderr).rstrip("\n")


def terminal_png(text, command, filename, max_lines=None):
    lines = [f"$ {command}", ""] + text.strip("\n").splitlines()
    if max_lines:
        lines = lines[:max_lines]
    width = max(len(l) for l in lines)
    fig_w = min(max(6.5, width * 0.092 + 0.6), 14)
    fig_h = max(1.2, len(lines) * 0.178 + 0.3)
    fig = plt.figure(figsize=(fig_w, fig_h), facecolor="#1e1e1e")
    fig.text(0.015, 0.985, "\n".join(lines), family="DejaVu Sans Mono", fontsize=9.2,
             color="#d4d4d4", va="top", ha="left", linespacing=1.38)
    fig.savefig(os.path.join(OUT, filename), dpi=170, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", filename)


def code_png(filename_py, func_names, out_name):
    """Syntax-highlighted image of selected functions, taken straight from the source file."""
    try:
        import ast
        from pygments import highlight
        from pygments.lexers import PythonLexer
        from pygments.formatters import ImageFormatter
    except ImportError:
        print("pygments not installed - skipping", out_name)
        return
    src = open(os.path.join(HERE, filename_py), encoding="utf8").read()
    tree = ast.parse(src)
    parts = [ast.get_source_segment(src, n) for n in tree.body
             if isinstance(n, ast.FunctionDef) and n.name in func_names]
    code = f"# {filename_py}\n\n" + "\n\n\n".join(parts) + "\n"
    fmt = ImageFormatter(style="monokai", font_name="DejaVu Sans Mono", font_size=15,
                         line_numbers=True, line_pad=3, image_pad=14)
    with open(os.path.join(OUT, out_name), "wb") as f:
        f.write(highlight(code, PythonLexer(), fmt))
    print("saved", out_name)


POS = {"Warehouse": (0, 0), "A": (2, 2), "B": (2.5, 0), "C": (2, -2), "D": (5, 0), "E": (3.8, 0)}


def draw_graph(filename, title, highlight_edges=(), order=None):
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    drawn = set()
    for u, nbrs in graph.items():
        for v, w in nbrs.items():
            if (v, u) in drawn:
                continue
            drawn.add((u, v))
            (x1, y1), (x2, y2) = POS[u], POS[v]
            hot = (u, v) in highlight_edges or (v, u) in highlight_edges
            ax.plot([x1, x2], [y1, y2], color="#c0392b" if hot else "#555",
                    lw=3.4 if hot else 1.8, zorder=1)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(w), ha="center", va="center", fontsize=10,
                    bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="#333"), zorder=3)
    for n, (x, y) in POS.items():
        if n == "Warehouse":
            ax.add_patch(FancyBboxPatch((x - 0.55, y - 0.25), 1.1, 0.5, boxstyle="round,pad=0.03",
                                        fc="#fdebd0", ec="black", lw=2, zorder=4))
            ax.text(x, y, "Warehouse", ha="center", va="center", fontweight="bold", fontsize=10, zorder=5)
        else:
            stop = order.index(n) + 1 if order and n in order else None
            ax.scatter([x], [y], s=1700, fc="#f5b7b1" if stop else "white", ec="black", lw=2, zorder=4)
            ax.text(x, y, f"{n}\nstop {stop}" if stop else n, ha="center", va="center",
                    fontweight="bold", fontsize=9 if stop else 12, zorder=5)
    ax.set_title(title, fontweight="bold")
    ax.set_xlim(-1, 5.8); ax.set_ylim(-2.7, 2.7); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, filename), dpi=150); plt.close(fig)
    print("saved", filename)


def workflow_png(filename):
    steps = ["Parcel Dataset\n(parcels.csv)", "Merge Sort\n(priority, deadline)",
             "0/1 Knapsack DP\n(vehicle capacity)", "Selected Parcels\n(their destinations)",
             "Dijkstra\n(shortest paths)", "Nearest Neighbour\nTSP (route + return)",
             "Final Delivery Plan"]
    # snake layout: row 1 runs left -> right (steps 1-4), row 2 right -> left (steps 5-7)
    pos = [(0, 1), (1, 1), (2, 1), (3, 1), (3, 0), (2, 0), (1, 0)]
    fig, ax = plt.subplots(figsize=(9.2, 3.9))
    bw, bh = 0.78, 0.5
    for (x, y), label in zip(pos, steps):
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02",
                                    fc="#eaf2f8", ec="#1f4e79", lw=1.6))
        ax.text(x, y, label, ha="center", va="center", fontsize=9.5)
    for (x1, y1), (x2, y2) in zip(pos, pos[1:]):
        if y1 == y2:
            d = 1 if x2 > x1 else -1
            ax.annotate("", xy=(x2 - d * bw / 2 - 0.0, y2), xytext=(x1 + d * bw / 2, y1),
                        arrowprops=dict(arrowstyle="->", lw=1.8, color="#1f4e79"))
        else:
            ax.annotate("", xy=(x2, y2 + bh / 2), xytext=(x1, y1 - bh / 2),
                        arrowprops=dict(arrowstyle="->", lw=1.8, color="#1f4e79"))
    ax.set_xlim(-0.6, 3.6); ax.set_ylim(-0.5, 1.6); ax.axis("off")
    ax.set_title("Mini-Courier Planner workflow", fontweight="bold")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, filename), dpi=150); plt.close(fig)
    print("saved", filename)


if __name__ == "__main__":
    terminal_png(run(["sorting.py"]), "python sorting.py", "sorted_output.png")
    terminal_png(run(["knapsack.py"]), "python knapsack.py", "dp_table.png")
    terminal_png(run(["dijkstra.py"]), "python dijkstra.py", "dijkstra_output.png")
    terminal_png(run(["tsp.py"]), "python tsp.py", "tsp_output.png")
    terminal_png(run(["graph.py"]), "python graph.py", "graph_output.png")
    terminal_png(run(["tests.py"]), "python tests.py", "tests_output.png")
    main_txt = run(["main.py", "--no-table"]).splitlines()
    first = next(i for i, l in enumerate(main_txt) if l.startswith("STEP 1")) - 1   # skip the graph block
    cut = next(i for i, l in enumerate(main_txt) if l.startswith("STEP 4")) - 1
    terminal_png("\n".join(main_txt[first:cut]), "python main.py", "main_output_1.png")
    terminal_png("\n".join(main_txt[cut:]), "python main.py   (continued)", "main_output_2.png")
    terminal_png(run(["main.py", "--capacity", "20", "--no-table"]),
                 "python main.py --capacity 20", "main_capacity20_output.png")
    perf = run(["performance.py"])
    terminal_png(perf, "python performance.py", "performance_table.png")
    draw_graph("graph_diagram.png", "Delivery Graph (distances in km)")
    draw_graph("route_diagram.png", "Delivery route: Warehouse > B > C > E > Warehouse (22 km)",
               highlight_edges={("Warehouse", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "B")},
               order=["B", "C", "E"])
    workflow_png("workflow_diagram.png")
    code_png("sorting.py", {"merge", "merge_sort"}, "code_sorting.png")
    code_png("knapsack.py", {"knapsack"}, "code_knapsack.png")
    code_png("dijkstra.py", {"dijkstra", "shortest_path"}, "code_dijkstra.png")
    code_png("tsp.py", {"nearest_neighbor"}, "code_tsp.png")
    print("\nAll screenshots saved in", OUT)
