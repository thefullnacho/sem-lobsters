#!/usr/bin/env bash
# Rebuild the historical data in a NEW directory beside the existing alpha archive.
# Run from repo root. SAT_PY must point at Python with python-sat installed.
set -euo pipefail
: "${SAT_PY:?set SAT_PY to the absolute Python executable with python-sat}"
repo=$PWD
d=$(mktemp -d "${1:-$HOME/graceful25}/history.XXXXXX")
echo "$d"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
for bin in history_gen alpha_edge alpha_cert_check leaf_map; do
    g++ -std=c++17 -O3 -fopenmp -march=native "analysis/$bin.cpp" -o "$d/$bin"
done
cd "$d"
sat() { "$SAT_PY" -B "$repo/analysis/history_sat.py" "$OMP_NUM_THREADS"; }
for n in {7..24}; do
    ./history_gen "$n" | ./alpha_edge "$n" 300 0 128 --cert "$n.cert" > "$n.left"
    ./alpha_edge "$n" 1000 1 128 --text --cert "$n.cert" < "$n.left" > "$n.rest"
    ./alpha_cert_check "$n" < "$n.cert"
done
cat {7..16}.rest | sat > early.sat
for n in {17..20}; do
    prev=rest
    for style in 28 29 30; do
        ./alpha_edge "$n" 3000 0 12 --style "$style" --text --cert "$n.extra" < "$n.$prev" > "$n.$style"
        prev=$style
    done
    ./alpha_cert_check "$n" < "$n.extra"
    sat < "$n.30" > "$n.sat"
done
sat < 21.rest > 21.sat
head -n 6480 22.rest | sat > 22.prefix
for n in 22 23 24; do
    cp "$n.rest" "$n.input"
    ./leaf_map < "$n.input" > "$n.moves"
    python3 -B "$repo/analysis/history_depth.py" "$d" "$n"
    sat < "$n.ball" > "$n.proof"
done
python3 -B "$repo/analysis/history_data.py" "$d" {7..26}
python3 -B "$repo/analysis/history_route.py" "$d" {7..26} | sat > walk.labels
python3 -B "$repo/analysis/history_pack.py" "$d"
