#!/usr/bin/env bash
# From repository root, using the archived gracious run and historical maps.
set -euo pipefail
base=${1:-$HOME/graceful25/gracious.UMcuxj}
history=${2:-$HOME/graceful25/history.t4xfXA}
work=$(mktemp -d)
echo "$work"
g++ -O3 -Wall -Wextra -Werror -std=c++17 analysis/inversions.cpp -o "$work/search"
PYTHONPATH=analysis python3 -B - "$base" "$history" "$work" <<'PY'
from pathlib import Path
import sys
import numpy as np
from leaf_io import load
base,history,work=map(Path,sys.argv[1:])
for n,total in [(25,36903),(26,58241)]:
    info,A=load(n,total,history/f"{n}.input",history/f"{n}.moves")
    live=np.ones(total,dtype=int)
    depth=np.zeros_like(live)
    while live.any():
        depth+=live
        nxt=(A@live==info[:,5]).astype(int)
        assert nxt.sum()<live.sum()
        live=nxt
    assert np.array_equal(np.column_stack((info,depth)),np.fromfile(base/f"{n}.meta",dtype="<i8").reshape(-1,7))
    info[:,0].tofile(work/f"{n}.keys")
    info[depth>=3,0].tofile(work/f"{n}.deepkeys")
PY
for n in 25 26; do
    "$work/search" "$n" 104 < "$work/$n.keys" > "$work/$n.fast"
    "$work/search" "$n" 16384 < "$work/$n.deepkeys" > "$work/$n.deep"
done
python3 -B analysis/inversions.py "$base" "$work" all
python3 -B analysis/inversion_report.py "$work/all.csv" "$work"
