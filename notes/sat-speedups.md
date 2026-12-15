# Faster alpha SAT for the next run

The order-27 run (`analysis/alpha_sat.py`, 900 s cap, 30 workers) spent 348 CPU-hours on the
first 73,788 of 112,297 trees: 66% proving UNSAT, 25% on parity-blocked trees (mostly
timeouts), 6% on other timeouts, 3% finding labelings. `analysis/alpha_sat_fast.py` is a
drop-in replacement with three additions, each switchable off for ablation:

1. **Prefilter** (`analysis/alpha_prefilter.py`): parity (Brinkmann et al. 2012, Cor. 4.2),
   diameter-4 non-caterpillars (Huang, Kotzig and Rosa 1982), and the pendant-path theorem
   ([diameter5.md](diameter5.md)). No search.
2. **Mirror symmetry break.** Within-class reversal maps alpha-labelings to
   alpha-labelings and swaps the vertex pairs at labels (0, m) and (lam, lam+1). An
   automorphism-invariant lexicographic condition keeps one of each mirror pair, so it is
   compatible with the existing sibling ordering. The argument is in the file docstring.
3. **Sum equation.** Edge values sum to m(m+1)/2. Because each class uses a fixed label
   set, sum_high (deg - ch) f - sum_low (deg - cl) f is a known constant for any cl, ch.
   A reachability pass over (cl, ch) in {0,1}^2 decides some trees outright (it contains
   the parity lemma); otherwise the (1,1) form, where leaves drop out, is encoded as a
   layered sum automaton over the internal vertices.

## Soundness

`analysis/sat_soundness.py` decides every tree of orders 7-15 with each variant (all on,
baseline, mirror only, sum only) and compares with the archived non-alpha lists: 0
disagreements. Orders 16-17 were running at the time of writing. Every SAT answer is
still checked labeling by labeling, as before.

## First timing (not the benchmark)

Ten trees from the sample, run with 2 workers while the order-27 run held 30 cores:

| variant | 8 UNSAT trees (run: 10-68 s each) | 2 run timeouts (900 s) |
|---|---|---|
| baseline | 9-66 s | both time out at 300 s |
| mirror only | 10-84 s | both time out |
| sum only | 1.2-33 s | both UNSAT, 32 s |
| all on | 0.3-4.2 s | both UNSAT, 2.7 s and 3.0 s |

Mirror alone does not help here, but with the sum equation the combination is about 10x
faster. Ten trees and a busy machine prove nothing yet.

## Benchmark, after the order-27 run finishes

Fixed-seed stratified sample of 480 trees from the run so far:
`~/graceful25/alpha/bench27/sample.sat` (SHA256SUMS beside it).

```sh
cd ~/graceful25/alpha/bench27
cut -d';' -f5- sample.sat | python3 -B ~/sem-lobsters/analysis/alpha_sat_fast.py 900 30 > all.out
python3 -B ~/sem-lobsters/analysis/sat_bench.py compare sample.sat all.out
```

Repeat with `--no-mirror`, `--no-sum` and `--no-prefilter` for the ablation. Any SAT/UNSAT
disagreement with the recorded run is a bug, and the speedups stay off until it is explained.
