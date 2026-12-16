"""Fixed-seed sample for step 3: for each order 22-26, 400 two-stage leftovers and 200 trees drawn
uniformly from all trees of that order (unlabeled, by index into gen_layout's output).

  python3 -B analysis/portfolio/step3_sample.py OUT_DIR

Leftovers: OUT_DIR/left{22,23,24}.txt (pinned stages, as for order 27), and
~/graceful25/alpha/full25/left.txt and full26/left.txt. Writes OUT_DIR/sample.tsv with columns:
id, order, source (left|all), alpha, tree. alpha is 1 or 0 at orders 25 and 26, from the complete
non-alpha lists ~/graceful25/history.t4xfXA/N.input. It is -1 (unknown) at 22-24, where N.input
is only a candidate set (notes/geometry/history/README.md). step3_run.py table fills it from the
solvers' checked answers.
"""

import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import canonical, parse_edges  # noqa: E402

COUNT = {22: 5623756, 23: 14828074, 24: 39299897, 25: 104636890, 26: 279793450}  # A000055
out = Path(sys.argv[1])
home = Path.home() / "graceful25"
gen = home / "alpha/full27/bin/gen_layout"


def canon(line):
    n, spec = line.strip().split(";")[-2:]
    return canonical(int(n), parse_edges(spec))


rnd = random.Random(20261215)
rows = []
for n in range(22, 27):
    left = out / f"left{n}.txt" if n <= 24 else home / f"alpha/full{n}/left.txt"
    left = [l.strip() for l in open(left) if l.strip()]
    complete = n >= 25  # N.input is the complete non-alpha list only at 25 and 26 here
    nonalpha = {canon(l) for l in open(home / f"history.t4xfXA/{n}.input") if l.strip()} if complete else set()
    picks = sorted(rnd.sample(range(COUNT[n]), 200))
    drawn, want = [], set(picks)
    p = subprocess.Popen([str(gen), str(n)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    for i, line in enumerate(p.stdout):
        if i in want:
            drawn.append(line.strip())
            if len(drawn) == len(want):
                break
    p.kill()
    p.wait()
    assert len(drawn) == 200
    for src, trees in (("left", rnd.sample(left, 400)), ("all", drawn)):
        for t in trees:
            rows.append((n, src, (0 if canon(t) in nonalpha else 1) if complete else -1, t))
with open(out / "sample.tsv", "w") as f:
    for i, (n, src, a, t) in enumerate(rows):
        print(i, n, src, a, t, sep="\t", file=f)
print(len(rows), "trees;", sum(1 for r in rows if r[2] == 0), "known without alpha")
