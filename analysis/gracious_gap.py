"""Gracious labels for every two-stage candidate at orders 7..24, with an independent check.

Every tree outside a candidate set (history N.rest) has a checked alpha certificate,
and an alpha-labeling is gracious. So a checked gracious witness for every candidate
covers the whole order.

Usage: python3 -B analysis/gracious_gap.py HISTORY_DIR GRACIOUS_BIN WORK_DIR [NMIN NMAX]
"""

import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from leaf_io import key, parse  # noqa: E402

BUDGETS = [(64, 512), (768, 1024), (16384, 4096)]  # same as gracious_run.sh


def decode(code, n):
    """Parenthesis code (2n bits, '1' = down) to edges, vertices numbered in preorder."""
    edges, path, k = [], [], 0
    for i in range(2 * n - 1, -1, -1):
        if code >> i & 1:
            if path:
                edges.append((path[-1], k))
            path.append(k)
            k += 1
        else:
            path.pop()
    assert k == n and not path
    return edges


def check(code, n, labels):
    edges = decode(code, n)
    g = [set() for _ in range(n)]
    for a, b in edges:
        g[a].add(b)
        g[b].add(a)
    assert key(g) == code, "decoded tree does not re-encode to its key"
    assert sorted(labels) == list(range(n)), "labels are not 0..n-1"
    assert sorted(abs(labels[a] - labels[b]) for a, b in edges) == list(range(1, n)), "not graceful"
    # 2-colour the tree; gracious means one colour class is lower on every edge.
    side = [None] * n
    side[0], stack = 0, [0]
    while stack:
        v = stack.pop()
        for u in g[v]:
            if side[u] is None:
                side[u] = 1 - side[v]
                stack.append(u)
    lower = {side[a] if labels[a] < labels[b] else side[b] for a, b in edges}
    assert len(lower) == 1, "an edge runs the wrong way"


def run(binary, n, tries, budget, keys):
    data = b"".join(struct.pack("<Q", k) for k in keys)
    out = subprocess.run([binary, str(n), str(tries), str(budget)], input=data,
                         capture_output=True, check=True).stdout.decode()
    found, missed = {}, []
    for line in out.splitlines():
        k, _, lab = line.split(";")
        if lab == "-":
            missed.append(int(k))
        else:
            found[int(k)] = list(map(int, lab.split()))
    return found, missed


def main():
    history, binary, work = map(Path, sys.argv[1:4])
    lo, hi = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (7, 24)
    work.mkdir(exist_ok=True)
    print("n,candidates,distinct,budget1,budget2,budget3,missed", flush=True)
    for n in range(lo, hi + 1):
        lines = [l for l in open(history / f"{n}.rest") if l.strip()]
        keys = sorted({key(parse(l)) for l in lines})
        todo, counts, witnesses = keys, [], {}
        for tries, budget in BUDGETS:
            found, todo = run(str(binary), n, tries, budget, todo)
            counts.append(len(found))
            witnesses.update(found)
        for k, lab in witnesses.items():
            check(k, n, lab)
        with open(work / f"{n}.witness", "w") as f:
            for k in sorted(witnesses):
                f.write(f"{k};{' '.join(map(str, witnesses[k]))}\n")
        if todo:
            with open(work / f"{n}.missed", "w") as f:
                f.writelines(f"{k}\n" for k in todo)
        print(n, len(lines), len(keys), *counts, len(todo), sep=",", flush=True)


if __name__ == "__main__":
    main()
