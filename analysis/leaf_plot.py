"""Render the saved results from inside notes/geometry."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from diameter_counts import count

ink, teal, orange, blue, muted = "#162d42", "#00776e", "#c84b21", "#395dc0", "#50657a"
plt.rcParams.update(
    {
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#bdccd8",
        "text.color": ink,
        "xtick.color": muted,
        "ytick.color": muted,
        "axes.labelcolor": ink,
    }
)
fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
fig.subplots_adjust(top=0.70, bottom=0.16, left=0.08, right=0.97, wspace=0.29)
fig.text(
    0.06,
    0.89,
    "The dip at diameter seven depends on what we count",
    fontsize=19,
    weight="bold",
)
rows = list(csv.DictReader(Path("leaf-layers.csv").read_text().splitlines()))
for name, title, n, color, fmt in [
    ("left25", "25 vertices, solver leftovers", 25, blue, "o--"),
    ("left26", "26 vertices, solver leftovers", 26, orange, "s-."),
    ("nonalpha26", "26 vertices, non-α", 26, teal, "o-"),
]:
    pop = count(n)
    assert sum(pop.values()) == {25: 104636890, 26: 279793450}[n]
    series = {int(r["diameter"]): int(r["trees"]) for r in rows if r["group"] == name}
    x = np.arange(4, 13)
    y = np.array([series[i] for i in x])
    axes[0].plot(
        x, 100 * y / sum(series.values()), fmt, color=color, label=title, lw=2, ms=5
    )
    axes[1].semilogy(x, 100 * y / [pop[i] for i in x], fmt, color=color, lw=2, ms=5)
for ax, title in zip(
    axes,
    ["Share of group at each diameter", "Share of each diameter in group · log scale"],
):
    ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xlabel("Diameter in edges", labelpad=8)
    ax.grid(axis="y", alpha=0.22)
    ax.axvspan(6.8, 7.2, color="#9babb8", alpha=0.16)
axes[0].set_yticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
axes[1].set_yticks(
    [100, 10, 1, 0.1, 0.01, 0.001], ["100%", "10%", "1%", "0.1%", "0.01%", "0.001%"]
)
fig.legend(loc="upper left", bbox_to_anchor=(0.05, 0.855), ncol=3, frameon=False)
fig.savefig("population.png", dpi=160)
data = json.loads(Path("leaf-route.json").read_text())
fig, axes = plt.subplots(2, 3, figsize=(13, 7.6))
fig.subplots_adjust(
    left=0.02, right=0.98, top=0.81, bottom=0.045, hspace=0.23, wspace=0.06
)
fig.text(0.045, 0.923, "Five leaf moves to an α-labeling", fontsize=22, weight="bold")
fig.text(
    0.045,
    0.865,
    "Each orange edge reattaches one leaf. The final numbers give a checked α-labeling with threshold 15.",
    fontsize=12,
    color=muted,
)
pos = {0: (0, 0)}
for theta, v in zip(
    np.arange(14) * np.pi / 7, [6, 4, 8, 10, 12, 14, 1, 2, 3, 16, 18, 20, 22, 24]
):
    for i in range(1 + (v >= 4)):
        pos[v + i] = (
            np.cos(theta) * (1.24 + i * 0.74),
            np.sin(theta) * (1.24 + i * 0.74),
        )
target = {
    5: (2.78, 0),
    9: (3.55, 0.6),
    11: (3.55, -0.65),
    13: (4.3, 1.2),
    15: (4.4, 0.25),
}
old = set()
for ax, (depth, k, edges) in zip(axes.flat, data["path"]):
    new = set(map(tuple, edges))
    added = new - old if old else set()
    if old:
        assert len(added) == len(old - new) == 1
        (v,) = set(next(iter(added))) & set(next(iter(old - new)))
        pos[v] = target[v]
    old = new
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-2.4, 4.9)
    ax.set_ylim(-2.35, 2.4)
    ax.set_title(
        f"{5 - depth}   /   "
        + (
            f"{depth} moves remaining"
            if depth > 1
            else "1 move remaining"
            if depth
            else "α-labeling found"
        ),
        fontsize=12,
        color=ink if depth else teal,
        weight="bold",
        loc="left",
    )
    for a, b in edges:
        ax.plot(
            *zip(pos[a], pos[b]),
            color=orange if (a, b) in added else "#8ca1b1",
            lw=2.9 if (a, b) in added else 1.45,
            zorder=1,
        )
    for v, (x, y) in pos.items():
        label = data["labels"][v]
        color = (
            (ink if label <= 15 else teal)
            if not depth
            else (orange if added and v in next(iter(added)) else ink)
        )
        ax.scatter(x, y, s=205 if not depth else 58, color=color, zorder=2)
        if not depth:
            ax.text(
                x,
                y,
                str(label),
                ha="center",
                va="center",
                fontsize=8,
                weight="bold",
                color="white",
            )
fig.savefig("route.png", dpi=160)
