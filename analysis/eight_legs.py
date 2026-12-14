"""Check the full order-26 family with at least eight legs at one vertex.
Run with the full26 archive directory as argument. Requires NumPy 2.
"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

directory = Path(sys.argv[1])
seen = {}
counts = Counter()


def visit(edges, source, labels):
    adj = [[] for _ in range(26)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    for hub, neighbors in enumerate(adj):
        if len(neighbors) < 9:
            continue
        legs = [
            u
            for u in neighbors
            if len(adj[u]) == 2 and len(adj[sum(adj[u]) - hub]) == 1
        ]
        if len(legs) < 8:
            continue

        def code(v, p):
            return "(" + "".join(sorted(code(w, v) for w in adj[v] if w != p)) + ")"

        core = (
            "("
            + "".join(sorted(code(w, hub) for w in neighbors if w not in legs[:8]))
            + ")"
        )
        assert len(core) == 20 and core not in seen
        seen[core] = source
        counts[len(legs), source] += 1
        if source != "UNSAT":
            assert sorted(labels) == list(range(26))
            pairs = [sorted((labels[u], labels[v])) for u, v in edges]
            assert sorted(b - a for a, b in pairs) == list(range(1, 26))
            assert max(a for a, b in pairs) < min(b for a, b in pairs)
            print(core, source, " ".join(f"{a}-{b}" for a, b in sorted(pairs)), sep=";")


print("rooted_core;source;edges_by_alpha_label")
for line in (directory / "left4.sat").open():
    status, _, lab, n, spec = line.strip().split(";")
    assert status in ("SAT", "UNSAT") and n == "26"
    visit(
        [tuple(map(int, e.split("-"))) for e in spec.split(",")],
        status,
        None if lab == "-" else list(map(int, lab.split())),
    )

for stage in range(1, 5):
    name = f"c{stage}.bin"
    rows = np.memmap(
        directory / name, mode="r", dtype=[("key", "<u8"), ("labels", "u1", 26)]
    )
    for start in range(0, len(rows), 1 << 20):
        batch = rows[start : start + (1 << 20)]
        x = batch["key"].copy()
        # At most one leg points toward the preorder root. Each other leg
        # contributes 1100 in the balanced-parenthesis encoding.
        match = (x >> 3) & (x >> 2) & ~(x >> 1) & ~x
        for row in batch[np.bitwise_count(match) >= 7]:
            stack = []
            edges = []
            for bit in format(row["key"], "052b"):
                if bit == "1":
                    v = len(edges) + 1 if stack else 0
                    if stack:
                        edges.append((stack[-1], v))
                    stack.append(v)
                else:
                    stack.pop()
            assert not stack and len(edges) == 25
            visit(edges, name, row["labels"].tolist())
print(sorted(counts.items()), file=sys.stderr)
assert len(seen) == 719


def rooted_counts(limit):
    # A rooted tree is a root plus an unordered multiset of rooted branches.
    # Add one repeatable branch type at a time, tracking total branch size.
    ways = [1] + [0] * (limit - 1)
    counts = [0]
    for size in range(1, limit + 1):
        counts.append(ways[size - 1])
        for _ in range(counts[-1]):
            for total in range(size, limit):
                ways[total] += ways[total - size]
    return counts


rooted = rooted_counts(10)
assert len(seen) == rooted[10]
for k in range(8, 13):
    assert sum(v for (legs, _), v in counts.items() if legs >= k) == rooted[26 - 2 * k]


# Count children of the root by returns to depth one.
def branches(core):
    depth = 0
    total = 0
    for char in core:
        depth += 1 if char == "(" else -1
        total += char == ")" and depth == 1
    return total


split = Counter(
    (branches(core) == 1, source != "UNSAT") for core, source in seen.items()
)
assert split[True, True] + split[True, False] == rooted[9]
print(split, file=sys.stderr)
