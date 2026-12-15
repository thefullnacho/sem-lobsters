"""Score the frozen order-27 inversion forecast (notes/inversions/README.md, frozen in 6af7ba5).

Uses only code from the freeze commit, imported from FROZEN (a `git archive 6af7ba5 analysis`
extraction), on:
  - the final order-27 non-alpha set (one tree per line, 'n;a-b,...') and its leaf-move
    map from the pinned mapper (leaf_map at 16940534, as in results27.md);
  - the archived gracious witnesses ~/graceful25/gracious.UMcuxj/27.gracious, restricted
    to those keys;
  - the 104-restart common search (inversions.cpp) on every key.

  python3 -B analysis/inversions27.py FROZEN NONALPHA MAP GRACIOUS_DIR WORK prep
      writes WORK/27.keys (run `search 27 104 < 27.keys > 27.fast` next)
  python3 -B analysis/inversions27.py FROZEN NONALPHA MAP GRACIOUS_DIR WORK score
"""

import csv
import hashlib
import sys
from pathlib import Path
from statistics import median

import numpy as np

frozen, trees, mapfile, base, work = map(Path, sys.argv[1:6])
phase = sys.argv[6]
sys.path.insert(0, str(frozen / "analysis"))
from inversions import graph, read, score  # noqa: E402  (frozen copies)
from leaf_io import load  # noqa: E402

N = 27
total = sum(1 for line in trees.open() if line.strip())
info, A = load(N, total, trees, mapfile)
live = np.ones(total, dtype=int)
depth = np.zeros_like(live)
while live.any():
    depth += live
    nxt = (A @ live == info[:, 5]).astype(int)
    assert nxt.sum() < live.sum()
    live = nxt
keys = info[:, 0]

if phase == "prep":
    keys.astype("<u8").tofile(work / "27.keys")
    print(total, "keys; depth counts", np.bincount(depth)[1:].tolist())
    sys.exit()

# Archived witnesses and metadata for the 169,832 two-stage misses; keep our keys.
src = base / "27.gracious"
assert hashlib.sha256(src.read_bytes()).hexdigest() in (frozen / "notes/gracious/SHA256SUMS").read_text()
labels = np.fromfile(src, dtype=[("k", "<u8"), ("f", "u1", N)])
meta = np.fromfile(base / "27.meta", dtype="<i8").reshape(-1, 7)
old = {int(r[0]): r for r in meta}
lab = {int(k): f for k, f in labels}
assert set(map(int, keys)) <= set(old) and set(old) == set(lab)
for i, k in enumerate(map(int, keys)):
    # Shape columns and move count must agree with the archive; only depth is recomputed.
    assert list(old[k][1:6]) == list(info[i, 1:6]), (k, old[k], info[i])

fast = read(work, N, "fast", set(map(int, keys)))
rows = []
for i, k in enumerate(map(int, keys)):
    diam, leaves, hub, arms, _moves = map(int, info[i, 1:6])
    d = int(depth[i])
    g = graph(k, N)
    assert max(map(len, g)) == hub and sum(len(v) == 1 for v in g) == leaves
    f = lab[k].tolist()
    first = best = score(g, k, f)
    if k in fast:
        val, new = fast[k]
        assert val == score(g, k, new)
        best = min(best, val)
    rows.append((N, k, d, hub, arms, N - leaves, first, best))

with (work / "27.csv").open("w") as stream:
    w = csv.writer(stream, lineterminator="\n")
    w.writerow(["n", "key", "depth", "degree", "legs", "internal", "first", "common"])
    w.writerows(rows)

print("trees", len(rows), "with a fast result", len(fast))
med = {}
for d in sorted({r[2] for r in rows}):
    a = [r for r in rows if r[2] == d]
    med[d] = median(r[7] for r in a)
    print("D", d, "trees", len(a), "median first", median(r[6] for r in a), "median common", med[d])

# Same pair comparison as inversion_report.py at the freeze commit.
a = np.array([[r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows])
scores = {}
for name, match in (("unmatched", []), ("matched", [1, 2, 3])):
    groups = {}
    for r in a:
        groups.setdefault(tuple(r[i] for i in match), [[], []])[int(r[0] > 1)].append(r[5])
    pairs = win = 0
    for shallow, deep in groups.values():
        if not shallow or not deep:
            continue
        s = np.sort(shallow)
        pairs += len(shallow) * len(deep)
        win += (np.searchsorted(s, deep, "left").sum() + np.searchsorted(s, deep, "right").sum()) / 2
    scores[name] = (pairs, win / pairs)
    print(name, "pairs", pairs, "score", win / pairs)

print("forecast 1 (median common strictly increases D=1,2,3):",
      "hit" if med[1] < med[2] < med[3] else "miss", [med[1], med[2], med[3]])
print("forecast 2 (unmatched in [0.57, 0.67]):", "hit" if 0.57 <= scores["unmatched"][1] <= 0.67 else "miss")
print("forecast 3 (matched in [0.45, 0.55]):", "hit" if 0.45 <= scores["matched"][1] <= 0.55 else "miss")
