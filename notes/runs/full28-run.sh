#!/bin/bash
# Order 28: the two pinned stages from order 27 (run.sh there), then the frozen residue_measure.py
# on the stage-2 leftovers. It decides each leftover SAT/UNSAT and records conflicts in one pass
# (the order 22-24 procedure). Headroom: 26 of 32 threads for stage 1, nice 10 throughout.
set -o pipefail
cd ~/graceful25/alpha/full28
PY=~/graceful25/alpha/spider/.venv/bin/python
A=/home/alex/sem-lobsters/analysis
date +%s > start
bin/gen_layout 28 2> gen.err \
 | OMP_NUM_THREADS=26 /usr/bin/time -o s1.time -f '%e %U' bin/alpha_edge 28 300 0 128 --text --style 0 2> s1.err \
 | OMP_NUM_THREADS=6 /usr/bin/time -o s2.time -f '%e %U' bin/alpha_edge 28 1000 1 512 --text --style 0 2> s2.err > left.txt
echo $? > status
date +%s > stages.end
sha256sum left.txt > left.sha256
cp left.txt S_stage2.txt && chmod a-w S_stage2.txt
[ "$(cat status)" = 0 ] || exit 1
date +%s > measure.start
(cd $A && $PY -B residue_measure.py 600 26) < left.txt > 28.meas 2> 28.meas.err || exit 2
date +%s > end
sha256sum 28.meas $A/residue_measure.py > SHA256SUMS.measure
