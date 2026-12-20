import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiments.common import ROOT

DATA_DIR = ROOT / "results" / "data"
PLOT_DIR = ROOT / "results" / "plots"


def ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOT_DIR.mkdir(parents=True, exist_ok=True)


def save_csv(name, rows):
    ensure_dirs()
    path = DATA_DIR / name
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"saved {path}")
    return path


def print_table(rows):
    keys = list(rows[0].keys())
    widths = [max(len(str(k)), *(len(str(r[k])) for r in rows)) for k in keys]
    print("  ".join(str(k).ljust(w) for k, w in zip(keys, widths)))
    for r in rows:
        print("  ".join(str(r[k]).ljust(w) for k, w in zip(keys, widths)))


def line_plot(name, x, series, xlabel, ylabel, title, logy=False):
    ensure_dirs()
    plt.figure(figsize=(7, 4.5))
    for label, values in series.items():
        plt.plot(x, values, marker="o", label=label)
    if logy:
        plt.yscale("log")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(x)
    plt.grid(alpha=0.3)
    if len(series) > 1:
        plt.legend()
    plt.tight_layout()
    path = PLOT_DIR / name
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"saved {path}")


def bar_plot(name, labels, values, ylabel, title, low=None, high=None, baseline=None, ylim=None):
    ensure_dirs()
    plt.figure(figsize=(8, 4.8))
    yerr = None
    if low is not None and high is not None:
        yerr = [[v - l for v, l in zip(values, low)], [h - v for v, h in zip(values, high)]]
    plt.bar(labels, values, yerr=yerr, capsize=4, color="#4c72b0")
    if baseline is not None:
        plt.axhline(baseline, color="gray", linestyle="--", linewidth=1)
    if ylim:
        plt.ylim(*ylim)
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(rotation=25, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    path = PLOT_DIR / name
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"saved {path}")


def draw_board(board, name, title, marks=None):
    ensure_dirs()
    rows, cols = board.grid.shape
    fig, ax = plt.subplots(figsize=(5.6, 5))
    ax.set_facecolor("#1f4e9c")
    colors = {0: "white", 1: "#e8c33a", 2: "#d03a3a"}
    for r in range(rows):
        for c in range(cols):
            ax.add_patch(plt.Circle((c, rows - 1 - r), 0.4, color=colors[int(board.grid[r, c])], ec="black"))
    for col, (label, color) in (marks or {}).items():
        ax.annotate(label, (col, rows - 0.1), ha="center", color=color, fontsize=9, fontweight="bold")
    ax.set_xlim(-0.6, cols - 0.4)
    ax.set_ylim(-0.6, rows + 0.4)
    ax.set_aspect("equal")
    ax.set_xticks(range(cols))
    ax.set_yticks([])
    ax.set_title(title, fontsize=10)
    plt.tight_layout()
    path = PLOT_DIR / name
    plt.savefig(path, dpi=150)
    plt.close(fig)
    print(f"saved {path}")
