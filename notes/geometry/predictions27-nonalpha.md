# Order 27 leaf geometry predictions: non-α trees

Frozen 2026-12-14, before any order-27 tree has been generated. This is the separate non-α entry that [predictions27.md](predictions27.md) reserves. It uses the same four definitions, the same pinned mapper and scorer, and the same hit and miss rules, with one change: S is the complete set of 27-vertex trees without an α-labeling, not the solver leftovers. A fifth forecast covers the size of S. Score each forecast separately. Report misses as well as hits. No confidence level is attached.

## Baselines

Both baselines are complete non-α sets, scored with the frozen scorer at `16940534130cca0799a2c091d8e234048f079ac2` without `--grade-leftovers`.

| Measure | 25 non-α | 26 non-α |
|---|---:|---:|
| Trees | 36,903 | 58,241 |
| Neighbor retention | 1,066,978 / 2,037,369 = 52.37% | 1,818,348 / 3,453,443 = 52.65% |
| Largest component share | 36,509 / 36,903 = 98.93% | 58,065 / 58,241 = 99.70% |
| Minimum conductance diameter cut | 6 to 7 (2,019 / 21,476 = 0.0940) | 7 to 8 (28,274 / 313,479 = 0.0902) |
| Runner-up cut | 7 to 8 (0.1020) | 6 to 7 (0.0990) |
| Escape shells | 34,939 / 1,801 / 146 / 15 / 2 | 55,142 / 2,842 / 232 / 21 / 4 |
| Maximum escape distance | 5 | 5 |
| Input SHA-256 | `cbaf297f…2309` | `313c2d3f…28ed` |

The order-26 row reproduces the non-α row in [the geometry note](README.md) exactly.

**Where the sets come from.** Order 26 is the 58,241 UNSAT results of [the order-26 SAT run](../alpha26.md).

Order 25 comes from SAT on the 52,174 two-stage leftovers, with a 900 s cap and the forkserver fix in `b34a306`:
- **SAT:** 15,271
- **UNSAT:** 36,864
- **Timed out:** 39

UNSAT plus timeouts is 36,903. That equals Brinkmann et al. 2012 for n = 25, and matches in every max-degree column from 4 through 21. The 39 timeouts therefore lack an α-labeling by subtraction from Brinkmann's count. A 4-hour SAT rerun on the 39 is under way as an independent check. If any of them comes back SAT, Brinkmann's table and this baseline are both in question, and this file must say so before order 27 is scored.

## Forecasts

| Measure | 27 hit | 27 miss |
|---|---|---|
| Neighbor retention | 52.0% to 53.5% inclusive | Below 52.0% or above 53.5% |
| Largest component share | Above 98.5% | At or below 98.5% |
| Minimum conductance diameter cut | Unique minimum at 7 to 8 (k = 7) | Any other minimum, a tie or no eligible cut |
| Maximum escape distance | 5 or 6 moves | At most 4 or at least 7 |
| Number of non-α trees | 85,000 to 100,000 inclusive | Outside that range |

The cut forecast is the weakest:
- The minimum moved from 6 to 7 between orders 25 and 26.
- In both orders the runner-up was the other one of the two, within about 10%.

The forecast bets that the move continues to hold rather than alternating with parity.

The count forecast is 1.46 to 1.72 times 58,241. It brackets the 25-to-26 ratio of 1.578.

## Rules

- **Scored population.** S is every 27-vertex free tree classified as having no α-labeling. Generate every tree once with gen_layout, as in [predictions27.md](predictions27.md). Run the two pinned stages, and preserve their unresolved set for that file's test first. Then resolve every remaining tree by longer passes, other styles or SAT. A positive classification must come with a checked labeling.
- **Unknowns.** Trees still undecided are not in S and not outside it. Do not score until none remain. If some can never be decided, report that and do not score.
- **Mixed evidence.** UNSAT results have no independently checked proof logs, as at order 26. No published non-α count exists for 27, so the count forecast has no outside cross-check.
- **Invalid runs.** Incomplete generation, duplicate trees or failed reconciliation of counts invalidate the run for this test.

## Scoring command

Same recipe as [predictions27.md](predictions27.md), with TREES set to the complete non-α list and without `--grade-leftovers`:

```sh
set -eu
rev=16940534130cca0799a2c091d8e234048f079ac2
work=$(mktemp -d)
git archive "$rev" analysis/leaf_map.cpp analysis/leaf_io.py analysis/leaf_score.py | tar -x -C "$work"
g++ -std=c++17 -O3 -march=native -fopenmp "$work/analysis/leaf_map.cpp" -o "$work/map"
OMP_NUM_THREADS=8 "$work/map" < "$TREES" > "$work/map.bin"
python3 "$work/analysis/leaf_score.py" 27 "$TREES" "$work/map.bin"
```

Compare the JSON against the table by hand, using exact fractions before rounding:
- retention is internal / moves
- largest share is largest / trees
- the cut is the single entry in minimizers
- escape is the length of shells

## Addendum, 2026-12-14 20:24 (no forecast changed)

The 4-hour SAT rerun on the 39 order-25 timeouts finished:
- **UNSAT:** 36
- **Still timed out at 14,400 s:** 3
- **SAT:** none

So 36,900 of the 36,903 order-25 non-α trees now have a direct SAT decision. The last 3 rest on subtraction from Brinkmann et al. alone. Nothing contradicts Brinkmann's table, and the baseline stands. Results are in ~/graceful25/alpha/full25/t39.sat.
- 2026-12-15: the 3 open trees are non-α by a parity lemma ([sat-timeouts27.md](../sat-timeouts27.md)), as are all 39 original timeouts. Order 25 is fully decided at 36,903, so the baseline is unchanged.
