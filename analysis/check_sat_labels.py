"""Check alpha_sat(_fast) SAT lines with barrientos.alpha_check, which shares no code with the solver.

  check_sat_labels.py EXPECTED < labelled
EXPECTED holds one tree per line (n;edges). Every input line must be SAT with labels that pass
alpha_check, and the trees must be exactly the EXPECTED trees. Prints the count; exits 1 on failure.
"""
import sys
from collections import Counter
from barrientos import alpha_check

want = Counter(l.strip() for l in open(sys.argv[1]) if l.strip())
got = Counter()
for line in sys.stdin:
    p = line.strip().split(';')
    tree = ';'.join(p[-2:])
    n = int(p[-2]); E = [tuple(map(int, e.split('-'))) for e in p[-1].split(',')]
    if p[0] != 'SAT' or alpha_check(n, E, [int(x) for x in p[2].replace(',', ' ').split()]) is None:
        sys.exit(f"FAIL {line.strip()[:120]}")
    got[tree] += 1
if got != want:
    sys.exit(f"FAIL tree sets differ: {sum((want - got).values())} missing, {sum((got - want).values())} extra")
print(f"{sum(got.values())} labelings checked")
