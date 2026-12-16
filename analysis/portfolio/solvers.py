"""One interface for every labeling solver in the repo.

Input: trees as text lines "n;u-v,u-v,..." (vertices 0..n-1; any leading ';' fields are dropped).

Output: one JSON record per (tree, solver, problem, budget). Each record has:
  outcome     FOUND (a labeling, checked by check.py), NONE (proved that none exists, with
              `proof` naming how), or BUDGET (gave up within the budget; proves nothing)
  labels      for FOUND: the labels, indexed by the vertices of `edges`, or of the input when
              `edges` is null
  work        the solver's own effort count, in `work_unit` (nodes, calls, draws, seconds...)
  seconds     wall seconds for this tree, when the solver reports it per tree, else null
              (batch_wall, batch_trees and workers give the batch's wall time instead)
  derived     for a labeling derived from another problem's labeling (an alpha-labeling yields
              graceful, gracious, odd-graceful and SEM), the source problem. The derived
              records repeat the source's work, so do not add their work up.

  python3 -B analysis/portfolio/solvers.py list
  python3 -B analysis/portfolio/solvers.py run SOLVER [key=value ...] [--log FILE] [--workers W] < trees
  python3 -B analysis/portfolio/solvers.py check LOG...

Binaries are built on demand into $PORTFOLIO_BIN (default ~/graceful25/portfolio/bin),
keyed by the source hash and build flags.
"""

import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANALYSIS = HERE.parent
sys.path.insert(0, str(ANALYSIS))
sys.path.insert(0, str(HERE))

import check as checker  # noqa: E402

BIN = Path(os.environ.get("PORTFOLIO_BIN", Path.home() / "graceful25/portfolio/bin"))
SAT_PYTHON = os.environ.get("PORTFOLIO_SAT_PYTHON", str(Path.home() / "graceful25/alpha/spider/.venv/bin/python"))


# ---------------------------------------------------------------- helpers

def parse_tree(line):
    n, edges = line.strip().split(";")[-2:]
    return int(n), edges


def edge_list(spec):
    return [tuple(map(int, e.split("-"))) for e in spec.split(",")]


def adjacency(n, spec):
    g = [[] for _ in range(n)]
    for a, b in edge_list(spec):
        g[a].append(b)
        g[b].append(a)
    return g


def center_key(n, spec):
    """leaf_io.key: canonical centre code (the key graceful25 and gracious expect)."""
    from leaf_io import key
    return key([set(a) for a in adjacency(n, spec)])


def decode_preorder(key, n):
    """Edges of the tree coded by key (1 opens a vertex, 0 closes, bit 2n-1 first), preorder numbering."""
    stack, edges, t = [], [], 0
    for i in range(2 * n - 1, -1, -1):
        if key >> i & 1:
            if stack:
                edges.append(f"{stack[-1]}-{t}")
            stack.append(t)
            t += 1
        else:
            stack.pop()
    assert not stack and t == n
    return ",".join(edges)


def build(name, sources, flags, compiler="g++"):
    """Compile once per (sources, flags); return the binary path."""
    h = hashlib.sha256()
    for s in sources:
        h.update(Path(s).read_bytes())
    h.update(" ".join(flags).encode())
    out = BIN / f"{name}-{h.hexdigest()[:12]}"
    if not out.exists():
        BIN.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        subprocess.run([compiler, *flags, "-o", str(tmp), str(sources[0])], check=True,
                       cwd=Path(sources[0]).parent)
        tmp.rename(out)
    return out


def from_alpha(n, spec, lab):
    """Labelings derived from an alpha-labeling (lower class takes 0..lam)."""
    edges = edge_list(spec)
    lam = max(min(lab[a], lab[b]) for a, b in edges)
    low = [x <= lam for x in lab]
    return {
        "graceful": list(lab),
        "gracious": list(lab),
        "odd": [2 * x if lo else 2 * x - 1 for x, lo in zip(lab, low)],
        "sem": [lam - x + 1 if lo else x + 1 for x, lo in zip(lab, low)],
    }


def from_gracious(n, spec, lab):
    edges = edge_list(spec)
    high = {max(lab[a], lab[b]) for a, b in edges}
    return {"graceful": list(lab), "odd": [2 * x - (x in high) for x in lab]}


def record(tree, solver, problem, budget, outcome, labels=None, edges=None, work=None,
           unit=None, seconds=None, proof=None, derived=None, certified=True, note=None):
    n, spec = parse_tree(tree)
    return {"tree": f"{n};{spec}", "n": n, "solver": solver, "problem": problem, "budget": budget,
            "outcome": outcome, "labels": labels, "edges": edges, "work": work, "work_unit": unit,
            "seconds": seconds, "proof": proof, "derived": derived, "certified": certified,
            "note": note}


def found_with_derived(tree, solver, budget, problem, labels, edges, work, unit, seconds, derive):
    n, spec = parse_tree(tree)
    out = [record(tree, solver, problem, budget, "FOUND", labels, edges, work, unit, seconds)]
    for p, lab in derive(n, edges or spec, labels).items():
        out.append(record(tree, solver, p, budget, "FOUND", lab, edges, work, unit, seconds, derived=problem))
    return out


def budget_with_derived(tree, solver, budget, problem, derived_problems, work, unit, seconds, note=None):
    out = [record(tree, solver, problem, budget, "BUDGET", work=work, unit=unit, seconds=seconds, note=note)]
    for p in derived_problems:
        out.append(record(tree, solver, p, budget, "BUDGET", work=work, unit=unit, seconds=seconds,
                          derived=problem, note=note))
    return out


def chunks(items, k):
    k = max(1, min(k, len(items)))
    return [items[i::k] for i in range(k)]


def parallel_lines(cmd, trees, workers, stdin_of=lambda t: t + "\n"):
    """Run a line-in/line-out binary on interleaved shards; return output lines in input order."""
    parts = chunks(list(enumerate(trees)), workers)

    def go(part):
        p = subprocess.run(cmd, input="".join(stdin_of(t) for _, t in part), capture_output=True,
                           text=True, check=True)
        lines = p.stdout.splitlines()
        assert len(lines) == len(part), (cmd, len(lines), len(part), p.stderr[-500:])
        return [(i, l) for (i, _), l in zip(part, lines)]

    with ThreadPoolExecutor(len(parts)) as pool:
        merged = sorted(x for r in pool.map(go, parts) for x in r)
    return [l for _, l in merged]


# ---------------------------------------------------------------- adapters
# Each adapter: run(trees, budget, workers) -> list of records (any order).

ALPHA_DERIVED = ("graceful", "gracious", "odd", "sem")


def run_alpha_edge(trees, budget, workers):
    cap = int(budget.get("cap", 300))
    order = int(budget.get("order", 0))
    restarts = int(budget.get("restarts", 128))
    style = int(budget.get("style", 0))
    exe = build("alpha_edge", [ANALYSIS / "alpha_edge.cpp"], ["-O3", "-march=native", "-std=c++17", "-fopenmp"])
    out = []
    by_n = {}
    for t in trees:
        by_n.setdefault(parse_tree(t)[0], []).append(t)
    for n, group in by_n.items():
        assert 3 <= n <= 31, "alpha_edge: 3..31 vertices"
        p = subprocess.run([str(exe), str(n), str(cap), str(order), str(restarts), "--text", "--rows",
                            "--style", str(style)], input="".join(t + "\n" for t in group),
                           capture_output=True, text=True, check=True,
                           env={**os.environ, "OMP_NUM_THREADS": str(workers)})
        rows = p.stdout.splitlines()[1:]
        assert len(rows) == len(group)
        for t, row in zip(group, rows):
            key, status, attempts, nodes, lam, labels = row.split(",")
            if status == "1":
                edges = decode_preorder(int(key), n)
                lab = list(map(int, labels.split()))
                out += found_with_derived(t, "alpha_edge", budget, "alpha", lab, edges, int(nodes),
                                          "nodes", None, from_alpha)
            else:
                out += budget_with_derived(t, "alpha_edge", budget, "alpha", ALPHA_DERIVED, int(nodes),
                                           "nodes", None)
    return out


def _sat(script, solver, trees, budget, workers, flags=()):
    seconds = str(budget.get("seconds", 900))
    p = subprocess.run([SAT_PYTHON, "-B", str(ANALYSIS / script), seconds, str(workers), *flags],
                       input="".join(t + "\n" for t in trees), capture_output=True, text=True, check=True)
    rows = p.stdout.splitlines()
    assert len(rows) == len(trees)
    out = []
    for t, row in zip(trees, rows):
        outcome, sec, labels, rest = row.split(";", 3)
        assert rest.strip() == t.strip()
        sec = float(sec)
        if outcome == "SAT":
            out += found_with_derived(t, solver, budget, "alpha", list(map(int, labels.split())), None,
                                      sec, "seconds", sec, from_alpha)
        elif outcome == "UNSAT":
            proof = "sat-unsat" if labels == "-" else labels  # alpha_sat_fast names no-search decisions
            out.append(record(t, solver, "alpha", budget, "NONE", work=sec, unit="seconds", seconds=sec,
                              proof=proof))
        else:
            out += budget_with_derived(t, solver, budget, "alpha", ALPHA_DERIVED, sec, "seconds", sec)
    return out


def run_alpha_sat(trees, budget, workers):
    return _sat("alpha_sat.py", "alpha_sat", trees, budget, workers)


def run_alpha_sat_fast(trees, budget, workers):
    flags = [f"--no-{k}" for k in ("prefilter", "mirror", "sum") if str(budget.get(k, "1")) == "0"]
    return _sat("alpha_sat_fast.py", "alpha_sat_fast", trees, budget, workers, flags)


def run_alpha_prefilter(trees, budget, workers):
    from alpha_prefilter import reason
    out = []
    for t in trees:
        n, spec = parse_tree(t)
        t0 = time.time()
        r = reason(adjacency(n, spec))
        dt = time.time() - t0
        if r:
            out.append(record(t, "alpha_prefilter", "alpha", budget, "NONE", work=0, unit="none",
                              seconds=dt, proof=r))
        else:
            out.append(record(t, "alpha_prefilter", "alpha", budget, "BUDGET", work=0, unit="none",
                              seconds=dt, note="no certificate applies"))
    return out


def run_brinkmann(trees, budget, workers):
    """Brinkmann's exact alpha-deficit program. Deficit 0 means alpha exists, but no labeling is printed."""
    from to_multicode import multicode
    timeout = float(budget.get("seconds", 600))
    exe64 = build("brinkmann", [ANALYSIS / "multi_alphadeficit.c"], ["-O3"], compiler="gcc")
    exe128 = build("brinkmann128", [ANALYSIS / "multi_alphadeficit.c"], ["-O3", "-DALPHA128"], compiler="gcc")

    def one(t):
        n, spec = parse_tree(t)
        exe = exe64 if n <= 63 else exe128
        t0 = time.time()
        try:
            p = subprocess.run([str(exe)], input=multicode(n, edge_list(spec)), capture_output=True,
                               timeout=timeout, check=True)
        except subprocess.TimeoutExpired:
            dt = time.time() - t0
            return budget_with_derived(t, "brinkmann", budget, "alpha", (), dt, "seconds", dt)
        dt = time.time() - t0
        (d,) = map(int, re.findall(rb"alpha-deficit (\d+): 1\b", p.stderr))
        if d == 0:
            return [record(t, "brinkmann", "alpha", budget, "FOUND", work=dt, unit="seconds", seconds=dt,
                           certified=False, note="deficit 0; the program prints no labeling")]
        return [record(t, "brinkmann", "alpha", budget, "NONE", work=dt, unit="seconds", seconds=dt,
                       proof=f"brinkmann alpha-deficit {d}")]

    with ThreadPoolExecutor(workers) as pool:
        return [r for rs in pool.map(one, trees) for r in rs]


def run_alpha_fix(trees, budget, workers):
    """Exhaustive with the label-0 vertex pinned, over every vertex: a complete alpha decider within cap."""
    cap = str(budget.get("cap", 4000000000))
    symm = str(budget.get("symm", 1))
    exe48 = build("alpha_fix", [ANALYSIS / "alpha_fix.c"], ["-O3"], compiler="gcc")
    exe128 = build("alpha_fix128", [ANALYSIS / "alpha_fix128.c"], ["-O3"], compiler="gcc")

    def one(t):
        n, spec = parse_tree(t)
        exe = exe48 if n < 48 else exe128
        nodes, capped = 0, False
        t0 = time.time()
        for x in range(n):
            p = subprocess.run([str(exe), cap, symm], input=f"{n};{spec};{x};Z\n", capture_output=True,
                               text=True, check=True)
            res, labels, used = p.stdout.strip().split(";")
            nodes += int(used)
            if res == "YES":
                dt = time.time() - t0
                return found_with_derived(t, "alpha_fix", budget, "alpha", list(map(int, labels.split(","))),
                                          None, nodes, "nodes", dt, from_alpha)
            capped |= res == "CAP"
        dt = time.time() - t0
        if capped:
            return budget_with_derived(t, "alpha_fix", budget, "alpha", ALPHA_DERIVED, nodes, "nodes", dt)
        return [record(t, "alpha_fix", "alpha", budget, "NONE", work=nodes, unit="nodes", seconds=dt,
                       proof="alpha_fix exhaustive over every label-0 vertex")]

    with ThreadPoolExecutor(workers) as pool:
        return [r for rs in pool.map(one, trees) for r in rs]


def run_graceful_search(trees, budget, workers):
    """analysis/graceful25.cpp, built per order. Fixed internal schedule; no budget knobs."""
    out = []
    by_n = {}
    for t in trees:
        by_n.setdefault(parse_tree(t)[0], []).append(t)
    for n, group in by_n.items():
        assert 4 <= n <= 31, "graceful search: 4..31 vertices"
        exe = build(f"graceful{n}", [ANALYSIS / "graceful25.cpp"],
                    ["-O3", "-march=native", "-std=c++17", "-fopenmp", f"-DORDER={n}"])
        keys = [center_key(*parse_tree(t)) for t in group]
        data = b"".join(struct.pack("<QQQ", k, 0, 0) for k in keys)
        p = subprocess.run([str(exe)], input=data, capture_output=True, check=True,
                           env={**os.environ, "OMP_NUM_THREADS": str(workers)})
        pad = (8 - (34 + n) % 8) % 8
        size = 32 + n + 2 + (pad or 8)  # graceful25.cpp: pad[PAD?PAD:8]
        assert len(p.stdout) == size * len(group)
        for i, (t, k) in enumerate(zip(group, keys)):
            r = p.stdout[i * size:(i + 1) * size]
            key, nodes, cpu_ns, first, attempts = struct.unpack("<QQQII", r[:32])
            stage = r[32 + n + 1]
            assert key == k
            sec = cpu_ns / 1e9
            if stage:
                out.append(record(t, "graceful_search", "graceful", budget, "FOUND", list(r[32:32 + n]),
                                  decode_preorder(k, n), nodes, "nodes", sec, note=f"stage {stage}"))
            else:
                out.append(record(t, "graceful_search", "graceful", budget, "BUDGET", work=nodes,
                                  unit="nodes", seconds=sec))
    return out


def run_gracious(trees, budget, workers):
    tries = str(budget.get("tries", 64))
    calls = str(budget.get("calls", 512))
    exe = build("gracious", [ANALYSIS / "gracious.cpp"], ["-O3", "-march=native", "-std=c++17", "-fopenmp"])
    out = []
    by_n = {}
    for t in trees:
        by_n.setdefault(parse_tree(t)[0], []).append(t)
    for n, group in by_n.items():
        assert 3 <= n <= 31, "gracious: 3..31 vertices"
        keys = [center_key(*parse_tree(t)) for t in group]
        p = subprocess.run([str(exe), str(n), tries, calls], input=b"".join(struct.pack("<Q", k) for k in keys),
                           capture_output=True, check=True, env={**os.environ, "OMP_NUM_THREADS": str(workers)})
        res = {}
        for line in p.stdout.decode().splitlines():
            k, used, labels = line.split(";")
            res[int(k)] = (int(used), labels)
        for t, k in zip(group, keys):
            used, labels = res[k]
            if labels != "-":
                out += found_with_derived(t, "gracious", budget, "gracious", list(map(int, labels.split())),
                                          decode_preorder(k, n), used, "calls", None, from_gracious)
            else:
                out += budget_with_derived(t, "gracious", budget, "gracious", ("graceful", "odd"), used, "calls", None)
    return out


VENDOR_FLAGS = ["-O3", "-DMAXN=128"]


def _vendor_lines(name, args, budget, trees, workers, problem, parse_ok):
    exe = build(name, [HERE / "vendor" / f"{name}.c"], VENDOR_FLAGS, compiler="gcc")
    lines = parallel_lines([str(exe), *args], trees, workers)
    out = []
    for t, line in zip(trees, lines):
        n, spec = parse_tree(t)
        parts = line.split(";")
        assert f"{parts[0]};{parts[1]}" == f"{n};{spec}"
        if parts[2]:
            labels = list(map(int, parts[2].split(",")))
            work, extra = parse_ok(parts[3:])
            out.append(record(t, name, problem, budget, "FOUND", labels, None, work, "nodes", None,
                              note=extra))
        else:
            work = int(parts[3].split()[1])
            out.append(record(t, name, problem, budget, "BUDGET", work=work, unit="nodes"))
    return out


def run_og_direct(trees, budget, workers):
    args = [str(budget.get("cap", 100000000))]
    return _vendor_lines("og_direct", args, budget, trees, workers, "odd", lambda r: (int(r[0]), None))


def run_og_restart(trees, budget, workers):
    args = [str(budget.get("cap", 100000)), str(budget.get("restarts", 200)), str(budget.get("seed", 1))]
    return _vendor_lines("og_restart", args, budget, trees, workers, "odd", lambda r: (int(r[0]), None))


def run_sem_direct(trees, budget, workers):
    args = [str(budget.get("cap", 2000)), str(budget.get("attempts", 200000)), str(budget.get("seed", 1))]
    return _vendor_lines("sem_direct", args, budget, trees, workers, "sem",
                         lambda r: (int(r[0]), f"attempts {r[1]}"))


def run_sem_core(trees, budget, workers):
    seed, draws = str(budget.get("seed", 1)), str(budget.get("draws", 65536))
    interior = str(budget.get("interior", 25))
    exe = build("sem_core", [ANALYSIS / "sem_core.cpp"], ["-O3", "-std=c++17"])
    for t in trees:
        assert 10 <= parse_tree(t)[0] <= 31, "sem_core: 10..31 vertices"
    lines = parallel_lines([str(exe), seed, draws, interior], trees, workers)
    out = []
    for t, line in zip(trees, lines):
        n, spec, labels, tries, calls, us = line.split(";")
        assert f"{n};{spec}" == t.strip()
        sec = int(us) / 1e6
        note = "skipped: interior too large" if tries == "0" else f"draws {tries}"
        if labels:
            out.append(record(t, "sem_core", "sem", budget, "FOUND", list(map(int, labels.split(","))), None,
                              int(calls), "leaf calls", sec, note=note))
        else:
            out.append(record(t, "sem_core", "sem", budget, "BUDGET", work=int(calls), unit="leaf calls",
                              seconds=sec, note=note))
    return out


SOLVERS = {
    # name: (adapter, problems it can answer, kind, order range, budget knobs)
    "alpha_prefilter": (run_alpha_prefilter, ("alpha",), "prover", "any", "none"),
    "alpha_edge": (run_alpha_edge, ("alpha",) + ALPHA_DERIVED, "search", "3-31", "cap order restarts style"),
    "alpha_sat": (run_alpha_sat, ("alpha",) + ALPHA_DERIVED, "complete", "any", "seconds"),
    "alpha_sat_fast": (run_alpha_sat_fast, ("alpha",) + ALPHA_DERIVED, "complete", "any",
                       "seconds prefilter mirror sum"),
    "brinkmann": (run_brinkmann, ("alpha",), "complete, no labeling", "3-127", "seconds"),
    "alpha_fix": (run_alpha_fix, ("alpha",) + ALPHA_DERIVED, "complete", "3-127", "cap symm"),
    "graceful_search": (run_graceful_search, ("graceful",), "search", "4-31", "none (fixed schedule)"),
    "gracious": (run_gracious, ("gracious", "graceful", "odd"), "search", "3-31", "tries calls"),
    "og_direct": (run_og_direct, ("odd",), "search", "3-127", "cap"),
    "og_restart": (run_og_restart, ("odd",), "search", "3-127", "cap restarts seed"),
    "sem_core": (run_sem_core, ("sem",), "search", "10-31", "seed draws interior"),
    "sem_direct": (run_sem_direct, ("sem",), "search", "3-127", "cap attempts seed"),
}


def run(name, trees, budget, workers=1):
    trees = [f"{parse_tree(t)[0]};{parse_tree(t)[1]}" for t in trees if t.strip()]
    t0 = time.time()
    recs = SOLVERS[name][0](trees, budget, workers)
    wall = time.time() - t0
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    commit = subprocess.run(["git", "-C", str(ANALYSIS), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    for r in recs:
        r["batch_wall"] = round(wall, 3)
        r["batch_trees"] = len(trees)
        r["workers"] = workers
        r["run_at"] = stamp
        r["commit"] = commit
        bad = checker.check_record(r)
        if bad:
            raise SystemExit(f"checker rejected {name} on {r['tree']} ({r['problem']}): {bad}")
    return recs


def main(argv):
    if not argv or argv[0] == "list":
        for k, (_, probs, kind, orders, knobs) in SOLVERS.items():
            print(f"{k:16} {kind:22} orders {orders:7} problems {','.join(probs):34} budget: {knobs}")
        return
    if argv[0] == "check":
        bad = total = 0
        for path in argv[1:]:
            for line in open(path):
                r = json.loads(line)
                total += 1
                e = checker.check_record(r)
                if e:
                    bad += 1
                    print("FAIL", r["solver"], r["problem"], r["tree"], e)
        print(f"{total} records, {bad} failures")
        sys.exit(1 if bad else 0)
    assert argv[0] == "run"
    name = argv[1]
    budget, log, workers = {}, None, 1
    rest = argv[2:]
    while rest:
        a = rest.pop(0)
        if a == "--log":
            log = rest.pop(0)
        elif a == "--workers":
            workers = int(rest.pop(0))
        else:
            k, v = a.split("=", 1)
            budget[k] = v
    recs = run(name, sys.stdin.readlines(), budget, workers)
    stream = open(log, "a") if log else sys.stdout
    for r in recs:
        stream.write(json.dumps(r, separators=(",", ":")) + "\n")
    counts = {}
    for r in recs:
        counts[(r["problem"], r["outcome"])] = counts.get((r["problem"], r["outcome"]), 0) + 1
    print(name, budget, {f"{p}:{o}": c for (p, o), c in sorted(counts.items())}, file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
