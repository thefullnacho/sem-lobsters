"""Audit first witnesses, compare fixed budgets and bound the deepest spiders."""

import csv
import hashlib
import sys
from pathlib import Path
from statistics import median

import numpy as np
from gracious_check import verify
from leaf_io import key


def graph(k, n):
    g = [set() for _ in range(n)]
    stack = []
    i = 0
    for b in bin(k)[2:]:
        if b == "0":
            stack.pop()
            continue
        if stack:
            g[stack[-1]].add(i)
            g[i].add(stack[-1])
        stack.append(i)
        i += 1
    assert not stack and i == n and key(g) == k
    return g


def score(g, k, f):
    verify(k, len(g), f)
    low = [v for v, a in enumerate(g) if f[v] < f[next(iter(a))]]
    high = set(range(len(g))) - set(low)
    inv = sum(f[v] > f[u] for v in low for u in high)
    balance = sum(
        (len(a) - 1) * f[v] * (1 if v in high else -1) for v, a in enumerate(g)
    )
    assert 2 * inv == balance - len(low) * (len(low) - 1) and inv > 0
    return inv


def bound(g, diam):
    if diam != 4:
        return 1
    # Hub in L by complementation. H consists exactly of its neighbors.
    m = len(g) - 1
    h = len(g[0])
    assert all(len(g[w]) == 1 for v in g[0] for w in g[v] if w)
    weights = sorted(len(g[v]) - 2 for v in g[0])
    candidates = []
    for x in range(max(weights) + 2):
        for w in set(weights):
            if x and w + 1 < x:
                continue
            rest = weights.copy()
            rest.remove(w)
            # Label m is high. Minimize the weighted sum with all other
            # high labels in [x+1,m-1], ignoring difference constraints.
            z = m * w
            for i, c in enumerate(rest):
                z += c * (m - 1 - i if c < 0 else x + len(rest) - i)
            if not any(weights) and (h - 1) * x % 3 != (-m * (m + 1)) % 3:
                continue  # No nonzero weights, so the identity must divide exactly.
            candidates.append(
                (3 * h * (2 * m - h + 1) // 2 - m * (m + 1) - (h - 1) * x + z + 2) // 3
            )
    return max(1, min(candidates))


def read(folder, n, stage, keys):
    out = {}
    for row in (folder / f"{n}.{stage}").read_text().splitlines():
        k, i, *f = map(int, row.split())
        assert k in keys and k not in out
        out[k] = (i, f)
    return out


def collect(base, work, n, phase):
    src = base / f"{n}.gracious"
    assert (
        hashlib.sha256(src.read_bytes()).hexdigest()
        in Path("notes/gracious/SHA256SUMS").read_text()
    )
    labels = np.fromfile(src, dtype=[("k", "<u8"), ("f", "u1", n)])
    data = np.fromfile(base / f"{n}.meta", dtype="<i8").reshape(-1, 7)
    meta = {int(k): list(map(int, r)) for k, *r in data}
    assert (
        sorted(meta) == labels["k"].tolist()
        and len(meta) == len(data) == {25: 36903, 26: 58241}[n]
    )
    deep = {k for k, r in meta.items() if r[-1] >= 3}
    fast = read(work, n, "fast", meta) if phase == "all" else {}
    more = read(work, n, "deep", deep) if phase != "first" else {}
    rows = []
    for k, f in labels:
        k = int(k)
        diam, leaves, hub, arms, _, d = meta[k]
        if phase == "deep" and d < 3:
            continue
        g = graph(k, n)
        assert max(map(len, g)) == hub and sum(len(v) == 1 for v in g) == leaves
        assert arms == max(
            sum(len(g[u]) == 2 and any(len(g[t]) == 1 for t in g[u] - {v}) for u in a)
            for v, a in enumerate(g)
        )
        f = f.tolist()
        orig = best = score(g, k, f)
        for stage in (fast, more):
            if k in stage:
                val, new = stage[k]
                assert val == score(g, k, new)
                if val < best:
                    best, f = val, new
            if stage is fast:
                common = best
        lb = bound(g, diam) if d >= 4 else 1
        assert lb <= best, (k, lb, best)
        rows.append(
            (
                n,
                k,
                d,
                hub,
                arms,
                n - leaves,
                orig,
                common,
                best,
                lb,
                " ".join(map(str, f)),
            )
        )
    return rows


if __name__ == "__main__":
    base, work = map(Path, sys.argv[1:3])
    phase = sys.argv[3]
    rows = []
    for n in (25, 26):
        rows += collect(base, work, n, phase)
    with (work / f"{phase}.csv").open("w") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(
            [
                "n",
                "key",
                "depth",
                "degree",
                "legs",
                "internal",
                "first",
                "common",
                "best",
                "lower",
                "labels",
            ]
        )
        w.writerows(rows)
    for n in (25, 26):
        for d in range(1, 6):
            a = [r for r in rows if r[0] == n and r[2] == d]
            if not a:
                continue
            print(
                n,
                d,
                len(a),
                [median(t) for t in list(zip(*a))[3:9]],
                sum(r[8] == r[9] for r in a),
            )
            if d == 5:
                for r in a:
                    print(r[:-1])
