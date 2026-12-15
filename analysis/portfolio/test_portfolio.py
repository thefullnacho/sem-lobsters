"""End-to-end test: every solver on a mixed set, every record checked, alpha answers vs the archive.

  python3 -B analysis/portfolio/test_portfolio.py [ARCHIVE_DIR] [LOG]

The test set holds, at orders 12 and 20, 15 archived non-alpha trees and 15 random trees each;
at order 27, 10 trees from the complete non-alpha list and 10 random trees; and 10 random trees
at order 40 for the solvers that accept it. Every FOUND record passes check.py (solvers.run
enforces this). An alpha FOUND on an archived non-alpha tree, or an alpha NONE on a tree the
archive does not list, fails the test.
"""

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import solvers  # noqa: E402
from check import canonical, parse_edges  # noqa: E402

archive = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "graceful25/history.t4xfXA")
log = sys.argv[2] if len(sys.argv) > 2 else None
NONALPHA27 = Path.home() / "graceful25/alpha/full27/nonalpha27.txt"


def random_tree(n, rnd):
    prufer = [rnd.randrange(n) for _ in range(n - 2)]
    degree = [1] * n
    for x in prufer:
        degree[x] += 1
    edges = []
    for x in prufer:
        leaf = min(v for v in range(n) if degree[v] == 1)
        edges.append((leaf, x))
        degree[leaf] -= 1
        degree[x] -= 1
    u, w = [v for v in range(n) if degree[v] == 1]
    edges.append((u, w))
    return f"{n};" + ",".join(f"{a}-{b}" for a, b in edges)


def canon(line):
    n, spec = solvers.parse_tree(line)
    return canonical(n, parse_edges(spec))


rnd = random.Random(20261215)
sets, nonalpha = {}, {}
for n, k in ((12, 15), (20, 15), (27, 10)):
    src = NONALPHA27 if n == 27 else archive / f"{n}.input"
    lines = [l.strip() for l in open(src) if l.strip()]
    nonalpha[n] = {canon(l) for l in lines}
    pick = rnd.sample(lines, k) + [random_tree(n, rnd) for _ in range(k)]
    sets[n] = [f"{solvers.parse_tree(l)[0]};{solvers.parse_tree(l)[1]}" for l in pick]
sets[40] = [random_tree(40, rnd) for _ in range(10)]

PLAN = {  # solver: (orders, budget)
    "alpha_prefilter": ((12, 20, 27, 40), {}),
    "alpha_edge": ((12, 20, 27), {"cap": 20000, "order": 1, "restarts": 64}),
    "alpha_sat": ((12, 20), {"seconds": 120}),
    "alpha_sat_fast": ((12, 20, 27, 40), {"seconds": 120}),
    "brinkmann": ((12, 20), {"seconds": 60}),
    "alpha_fix": ((12,), {"cap": 100000000}),
    "graceful_search": ((12, 20, 27), {}),
    "gracious": ((12, 20, 27), {"tries": 64, "calls": 512}),
    "og_direct": ((12, 20, 27, 40), {"cap": 1000000}),
    "og_restart": ((12, 20, 27, 40), {"cap": 100000, "restarts": 50}),
    "sem_core": ((12, 20, 27), {"draws": 65536}),
    "sem_direct": ((12, 20, 27, 40), {"cap": 2000, "attempts": 20000}),
}

fail = 0
out = open(log, "w") if log else None
for name, (orders, budget) in PLAN.items():
    for n in orders:
        recs = solvers.run(name, sets[n], budget, workers=8)
        tally = {}
        for r in recs:
            tally[(r["problem"], r["outcome"])] = tally.get((r["problem"], r["outcome"]), 0) + 1
            if out:
                out.write(json.dumps(r, separators=(",", ":")) + "\n")
            if r["problem"] == "alpha" and n in nonalpha:
                known_none = canon(r["tree"]) in nonalpha[n]
                if (r["outcome"] == "FOUND" and known_none) or (r["outcome"] == "NONE" and not known_none):
                    fail += 1
                    print("DISAGREE", name, n, r["outcome"], r["tree"])
        print(f"{name:16} n={n:2} " + " ".join(f"{p}:{o}={c}" for (p, o), c in sorted(tally.items())))
print("failures", fail)
sys.exit(1 if fail else 0)
