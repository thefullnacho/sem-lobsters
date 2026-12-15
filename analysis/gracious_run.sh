#!/usr/bin/env bash
# Run from the repo root. Use a new directory beside the existing local archives.
set -euo pipefail
base=${1:-$HOME/graceful25}
history=${2:-$base/history.t4xfXA}
work=$(mktemp -d "$base/gracious.XXXXXX")
echo "$work"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -Werror -march=native -fopenmp analysis/gracious.cpp -o "$work/gracious"
python3 -B analysis/gracious_sets.py "$history" "$base/alpha" "$work"
misses(){
    python3 -c 'import sys,struct
for line in sys.stdin:
    k,c,x=line.strip().split(";")
    if x=="-":sys.stdout.buffer.write(struct.pack("<Q",int(k)))'
}
for n in 25 26 27; do
    "$work/gracious" "$n" 64 512 < "$work/$n.keys" > "$work/$n.out"
    misses < "$work/$n.out" | "$work/gracious" "$n" 768 1024 > "$work/$n.retry.out"
    misses < "$work/$n.retry.out" | "$work/gracious" "$n" 16384 4096 > "$work/$n.last.out"
done
python3 -B analysis/gracious_check.py "$base/alpha" "$work"
python3 -B analysis/gracious_spider.py "$work/gracious" > "$work/comets.csv"
checks=$PWD/notes/gracious/SHA256SUMS
(cd "$work" && sha256sum -c "$checks")
