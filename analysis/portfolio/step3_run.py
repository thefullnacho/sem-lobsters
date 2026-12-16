"""Step 3: every solver on the step-3 sample under a matched per-tree budget, then a cost table.

  python3 -B analysis/portfolio/step3_run.py DIR run [SECONDS] [WORKERS]   # writes DIR/runs/*.jsonl
  python3 -B analysis/portfolio/step3_run.py DIR table                     # writes DIR/cost.tsv, prints a summary

Matched budget: each solver gets about SECONDS (default 10) of single-core time per tree.
- SAT, Brinkmann: a wall-clock cap.
- Count-based searches: a work cap, converted from seconds with RATE, the seconds per work unit
  measured single-threaded on order-25 sample trees (2026-12-15, this machine). See
  notes/portfolio.md, step 3.
- graceful_search has a fixed internal schedule (at most about 8.6M nodes) and no knob.
- alpha_prefilter costs nothing.

Cost of a solve: the measured per-tree seconds where the solver reports them (SAT, Brinkmann,
alpha_fix, sem_core, graceful_search, prefilter), otherwise work x RATE.
"""

import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import solvers  # noqa: E402

RATE = {  # seconds per work unit, single core
    "alpha_edge": 8.21e-08,      # nodes, cap 1000, order 1 attempts
    "alpha_fix": 1.25e-08,       # nodes
    "gracious": 2.73e-08,        # calls
    "og_direct": 1.15e-08,       # nodes
    "og_restart": 2.32e-07,      # nodes
    "sem_direct": 3.19e-08,      # nodes
    "sem_core_draw": 1.31e-07,   # per draw (sem_core reports measured seconds)
}


def budgets(seconds, n):
    s = seconds
    return {
        "alpha_prefilter": {},
        "alpha_edge": {"cap": 1000, "order": 1, "restarts": math.ceil(s / RATE["alpha_edge"] / 1000)},
        "alpha_sat": {"seconds": s},
        "alpha_sat_fast": {"seconds": s},
        "brinkmann": {"seconds": s},
        "alpha_fix": {"cap": math.ceil(s / RATE["alpha_fix"] / n)},
        "graceful_search": {},
        "gracious": {"tries": math.ceil(s / RATE["gracious"] / 512), "calls": 512},
        "og_direct": {"cap": math.ceil(s / RATE["og_direct"] / (n - 1))},
        "og_restart": {"cap": 100000, "restarts": max(1, math.ceil(s / RATE["og_restart"] / 100000 / (n - 1)))},
        "sem_core": {"draws": math.ceil(s / RATE["sem_core_draw"]), "interior": 31},
        "sem_direct": {"cap": 2000, "attempts": math.ceil(s / RATE["sem_direct"] / 2000)},
    }


def load_sample(d):
    return [l.rstrip("\n").split("\t") for l in open(d / "sample.tsv")]


def run(d, seconds, workers):
    rows = load_sample(d)
    (d / "runs").mkdir(exist_ok=True)
    for n in sorted({int(r[1]) for r in rows}):
        trees = [r[4] for r in rows if int(r[1]) == n]
        for name, b in budgets(seconds, n).items():
            path = d / "runs" / f"{name}.{n}.jsonl"
            if path.exists():
                continue
            recs = solvers.run(name, trees, b, workers)
            tmp = path.with_suffix(".tmp")
            with open(tmp, "w") as f:
                for r in recs:
                    f.write(json.dumps(r, separators=(",", ":")) + "\n")
            tmp.rename(path)
            tally = {}
            for r in recs:
                tally[(r["problem"], r["outcome"])] = tally.get((r["problem"], r["outcome"]), 0) + 1
            print(n, name, b, dict(sorted(tally.items())), flush=True)


MEASURED = {"alpha_sat", "alpha_sat_fast", "brinkmann", "alpha_fix", "sem_core", "graceful_search",
            "alpha_prefilter"}


def cost(r):
    if r["solver"] in MEASURED and r["seconds"] is not None:
        return r["seconds"]
    return r["work"] * RATE[r["solver"]]


COMPLETE = ("alpha_sat_fast", "alpha_sat", "brinkmann", "alpha_fix", "alpha_prefilter", "alpha_edge")


def truth(d, rows):
    """Alpha status per tree: every decided alpha answer must agree, and with the sample's label when known."""
    seen = {}
    for path in sorted((d / "runs").glob("*.jsonl")):
        for line in open(path):
            r = json.loads(line)
            if r["problem"] == "alpha" and r["solver"] in COMPLETE and r["outcome"] != "BUDGET":
                seen.setdefault(r["tree"], set()).add(r["outcome"] == "FOUND")
    out = {}
    for i, n, src, alpha, tree in rows:
        v = seen.get(tree, set())
        assert len(v) == 1, (tree, v)
        a = int(v.pop())
        assert alpha == "-1" or int(alpha) == a, (tree, alpha, a)
        out[tree] = str(a)
    return out


def table(d):
    rows = load_sample(d)
    known = truth(d, rows)
    ids = {r[4]: (r[0], r[1], r[2], known[r[4]]) for r in rows}
    out = []
    for path in sorted((d / "runs").glob("*.jsonl")):
        for line in open(path):
            r = json.loads(line)
            i, n, src, alpha = ids[r["tree"]]
            out.append([i, n, src, alpha, r["solver"], r["problem"], r["derived"] or "", r["outcome"],
                        r["work"], r["work_unit"], f"{cost(r):.6g}", r["proof"] or ""])
    with open(d / "cost.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "order", "source", "alpha", "solver", "problem", "derived", "outcome", "work",
                    "unit", "seconds", "proof"])
        w.writerows(out)
    # Summary: per problem and solver, decided share and median seconds of decided trees.
    from statistics import median
    groups = {}
    for i, n, src, alpha, s, p, der, o, *_rest in out:
        groups.setdefault((p, s), []).append((o, float(_rest[2]), src, alpha))
    for (p, s), v in sorted(groups.items()):
        dec = [c for o, c, *_ in v if o != "BUDGET"]
        print(f"{p:9} {s:16} trees {len(v):5} decided {len(dec):5} ({100*len(dec)/len(v):5.1f}%) "
              f"median s {median(dec) if dec else float('nan'):.4f}")


if __name__ == "__main__":
    d = Path(sys.argv[1])
    if sys.argv[2] == "run":
        run(d, float(sys.argv[3]) if len(sys.argv) > 3 else 10.0, int(sys.argv[4]) if len(sys.argv) > 4 else 30)
    else:
        table(d)
