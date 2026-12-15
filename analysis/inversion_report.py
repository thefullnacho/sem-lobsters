"""Summaries, matched pair comparisons, and plots for the inversion experiment."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

src, dest = map(Path, sys.argv[1:3])
with src.open() as f:
    reader = csv.DictReader(f)
    rows = list(reader)
with (dest / "deep.csv").open("w") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(r for r in rows if int(r["depth"]) >= 3)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True, layout="constrained")
with (dest / "summary.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "order",
            "depth",
            "trees",
            "degree",
            "legs",
            "internal",
            "first",
            "common",
            "best",
            "exact",
        ]
    )
    for n, ax in zip((25, 26), axes):
        a = np.array(
            [[int(r[c]) for c in list(r)[2:-1]] for r in rows if int(r["n"]) == n]
        )
        for d in range(1, 6):
            b = a[a[:, 0] == d]
            w.writerow(
                [
                    n,
                    d,
                    len(b),
                    *np.median(b[:, 1:-1], axis=0),
                    sum(b[:, -2] == b[:, -1]),
                ]
            )
        for match in [[], [2], [1, 2, 3]]:
            groups = {}
            for r in a:
                key = tuple(r[i] for i in match)
                groups.setdefault(key, [[], []])[int(r[0] > 1)].append(r[5])
            total = win = 0
            for shallow, deep in groups.values():
                if not shallow or not deep:
                    continue
                s = np.sort(shallow)
                total += len(shallow) * len(deep)
                win += (
                    np.searchsorted(s, deep, "left").sum()
                    + np.searchsorted(s, deep, "right").sum()
                ) / 2
            print(n, match, total, win / total)
        print(n, "improved", sum(a[:, 6] < a[:, 4]), "exact", sum(a[:, 6] == a[:, 7]))
        ax.set_title(f"Order {n}", loc="left", fontweight="bold")
        for i, color, name, delta in [
            (4, "#aa4907", "First witness", -0.10),
            (5, "#036b72", "With 104 restarts", 0.10),
        ]:
            q = np.array(
                [np.percentile(a[a[:, 0] == j, i], [25, 50, 75]) for j in range(1, 6)]
            ).T
            x = np.arange(1, 6) + delta
            ax.vlines(x, q[0], q[2], color=color, linewidth=3, alpha=0.5)
            ax.scatter(x, q[1], color=color, label=name, s=42)
        ax.set_xticks(range(1, 6))
        ax.set_xlabel("Leaf moves to α")
        ax.set_ylim(0, 32)
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Inversions  •  median and middle 50%")
axes[0].legend(frameon=False, loc="upper left")
fig.suptitle("Gracious witnesses by escape distance", fontsize=16)
fig.savefig(dest / "comparison.png", dpi=160)
