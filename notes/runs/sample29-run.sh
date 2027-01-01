#!/bin/bash
# Order-29 1-in-16 hash sample for notes/predictions-flat.md
set -o pipefail
cd ~/graceful25/alpha/sample29
PY=~/graceful25/alpha/spider/.venv/bin/python
A=/home/alex/sem-lobsters/analysis
D=$PWD  # fixed 2027-01-01: $PWD was read after a cd below, so the original run wrote an empty 29.keys
date +%s > start
bin/gen_layout 29 2> gen.err | bin/hash_sample 16 2029 2> sample.err \
 | OMP_NUM_THREADS=20 bin/alpha_edge 29 300 0 128 --text --style 0 2> s1.err \
 | OMP_NUM_THREADS=4 bin/alpha_edge 29 1000 1 512 --text --style 0 2> s2.err > left.txt || exit 1
date +%s > stages.end
(cd $A && $PY -B residue_measure.py 1800 24) < left.txt > 29.meas 2> meas.err || exit 2
(cd $A && $PY -B degree_settle.py 1800 24) < <(cd $A && $PY -B -c "
from degree_block import key
import sys
for k in sorted({key(l) for l in open(sys.argv[1])}): print('|'.join(','.join(map(str, c)) for c in k))" $D/29.meas) > 29.keys 2> keys.err || exit 3
date +%s > end
sha256sum left.txt 29.meas 29.keys > SHA256SUMS
