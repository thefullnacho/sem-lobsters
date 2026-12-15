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

`analysis/sat_soundness.py` decides every tree of orders 7-17 (81,123 trees) with each variant (all on,
baseline, mirror only, sum only) and compares with the archived non-alpha lists: 0
disagreements. Every SAT answer is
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

## Benchmark (2026-12-15, after the order-27 run)

**Setup.**
- **Sample.** 480 trees drawn with a fixed seed from the run's first 73,788 results: `~/graceful25/alpha/bench27/sample.sat`, with SHA256SUMS beside it. Report in `report.txt`.
- **Run.** 900 s cap, 30 workers, the machine otherwise idle.
- **Baseline.** The run's own recorded times, which were also taken under a 30-worker load.
- **Hours.** All figures are summed CPU hours per stratum.

| Stratum | Trees | Run (alpha_sat.py) | All on | No prefilter | No mirror | No sum |
|---|---:|---:|---:|---:|---:|---:|
| Timeouts, not parity | 40 | 10.00 h (all capped) | 0.06 h | 0.06 h | 0.10 h | 7.76 h (10 still capped) |
| Timeouts, parity | 20 | 5.00 h | 0.00 h | 0.00 h | 0.00 h | 0.00 h |
| UNSAT 100-900 s | 120 | 7.55 h | 0.14 h | 0.14 h | 0.22 h | 3.21 h |
| UNSAT 10-100 s | 120 | 0.97 h | 0.08 h | 0.08 h | 0.11 h | 0.48 h |
| UNSAT under 10 s | 60 | 0.05 h | 0.03 h | 0.03 h | 0.03 h | 0.03 h |
| SAT | 120 | 0.10 h | 0.06 h | 0.06 h | 0.06 h | 0.11 h |
| **Total** | 480 | **23.67 h** | **0.36 h** | 0.36 h | 0.52 h | 11.60 h |
| Wall | | | 49 s | 49 s | 71 s | 1,526 s |

**Disagreements.** Zero, in every variant. No tree flipped between SAT and UNSAT.

**What each piece contributes.**
- **The sum equation does almost all of it.** With everything on, the sample costs about 65 times less CPU than in the run. Every one of the 60 run timeouts is decided, the slowest in about 31 s. Without the sum equation, 10 of the 40 non-parity timeouts still hit the cap.
- **The mirror break** adds about 1.5x on top of the sum equation, and about 2x on its own on the slow UNSAT trees.
- **The prefilter** adds nothing once the sum equation is on. The sum's reachability pass already decides the parity trees, and the diameter-4 and pendant-path trees are quick for it anyway. The prefilter still documents why a tree was decided without search.
- **SAT trees** are slightly faster, so finding labelings is not slowed.

**Recommendation.** Use `alpha_sat_fast.py` with all options for future orders, and keep the old encoding as a cross-check on a sample.

**Soundness evidence for its UNSAT answers.**
- the two symmetry and equation arguments in the docstring;
- every tree of orders 7-17 agrees with the archive;
- 0 disagreements on the 420 sample trees the run had already decided.
