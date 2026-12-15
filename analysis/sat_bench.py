"""Benchmark alpha_sat_fast.py variants against recorded alpha_sat.py runs.

  python3 -B analysis/sat_bench.py sample RUN_OUTPUT OUT SEED      # draw a stratified sample
  python3 -B analysis/sat_bench.py compare SAMPLE VARIANT_OUTPUT   # report vs recorded times

sample: reads alpha_sat.py output lines (OUTCOME;seconds;labels;tree) and keeps, with a
fixed seed, up to 40 non-parity timeouts, 20 parity timeouts, 120 UNSAT taking 100-900 s,
120 UNSAT taking 10-100 s, 60 UNSAT under 10 s and 120 SAT. Each line is prefixed with its
stratum. Feed the sample's tree field to alpha_sat_fast.py, for example
  cut -d';' -f5- SAMPLE | python3 -B analysis/alpha_sat_fast.py 900 30 [--no-...] > VARIANT
compare: joins by line order, flags any SAT/UNSAT disagreement (a bug in one of them),
and prints per-stratum totals, median ratio and the count of new timeouts.
"""

import random
import statistics
import sys

from parity_block import blocked
from branch_effort import parse

QUOTA = {"T-other": 40, "T-parity": 20, "UNSAT-slow": 120, "UNSAT-mid": 120, "UNSAT-fast": 60, "SAT": 120}


def stratum(line):
    out, sec, _labels, tree = line.split(";", 3)
    sec = float(sec)
    if out == "T":
        return "T-parity" if blocked(parse(tree)) else "T-other"
    if out == "SAT":
        return "SAT"
    return "UNSAT-slow" if sec >= 100 else "UNSAT-mid" if sec >= 10 else "UNSAT-fast"


def sample(run, out, seed):
    groups = {k: [] for k in QUOTA}
    for line in open(run):
        if line.strip():
            groups[stratum(line.strip())].append(line.strip())
    rnd = random.Random(seed)
    with open(out, "w") as f:
        for k, q in QUOTA.items():
            for line in rnd.sample(groups[k], min(q, len(groups[k]))):
                print(f"{k};{line}", file=f)


def compare(sample_path, variant_path):
    base = [l.strip().split(";", 4) for l in open(sample_path) if l.strip()]
    new = [l.strip().split(";", 3) for l in open(variant_path) if l.strip()]
    assert len(base) == len(new), (len(base), len(new))
    rows = {}
    bad = 0
    for (k, bo, bs, _bl, bt), (no, ns, reason, nt) in zip(base, new):
        assert bt == nt
        if {bo, no} == {"SAT", "UNSAT"}:
            bad += 1
            print("DISAGREE", bo, no, bt)
        rows.setdefault(k, []).append((float(bs), float(ns), bo, no, reason))
    print("disagreements", bad)
    tb = tn = 0.0
    for k in QUOTA:
        r = rows.get(k, [])
        if not r:
            continue
        b = sum(x[0] for x in r)
        n = sum(x[1] for x in r)
        tb, tn = tb + b, tn + n
        ratio = statistics.median(x[1] / max(x[0], 0.01) for x in r)
        newT = sum(x[3] == "T" and x[2] != "T" for x in r)
        solvedT = sum(x[2] == "T" and x[3] != "T" for x in r)
        pre = sum(x[4] not in ("-",) and x[3] == "UNSAT" for x in r)
        print(f"{k:11} n={len(r):4} base={b/3600:6.2f}h new={n/3600:6.2f}h median_ratio={ratio:.2f} "
              f"timeouts_solved={solvedT} new_timeouts={newT} no_search={pre}")
    print(f"total base={tb/3600:.2f}h new={tn/3600:.2f}h")


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        sample(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        compare(sys.argv[2], sys.argv[3])
