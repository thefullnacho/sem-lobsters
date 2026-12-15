# Order 27 results

## Two-stage solver leftovers: scored against predictions27.md

The run used the pinned revision `16940534` with `--style 0`, without certificates. It ran from 2026-12-14 16:25 to 19:45 EST, 12,004 s wall, in ~/graceful25/alpha/full27 (run.sh).

| Step | Trees | Solved | Unresolved | Wall |
|---|---:|---:|---:|---:|
| gen_layout 27 | 751,065,460 (= A000055(27)) | | | overlapped |
| Stage 1: `alpha_edge 27 300 0 128` | 751,065,460 | 748,390,155 | 2,675,305 | 11,917 s |
| Stage 2: `alpha_edge 27 1000 1 512` | 2,675,305 | 2,505,473 | 169,832 | 12,004 s, overlapped |

**Checks.**
- Generation emitted the full count.
- Both stage counts reconcile.
- The 169,832 unresolved trees are distinct.
- S was preserved as the read-only S_stage2.txt before any further pass. Its SHA-256 is `b5006498c890f004bfc15277b2cfa437bcc0e9c07c83373e8dd304d3c085422c`.

**Scoring.** Frozen scorer built from `16940534`, with `--grade-leftovers`:

| Measure | Forecast | Order 27 | Verdict |
|---|---|---|---|
| Neighbor retention | 48% to 52% | 6,010,036 / 12,236,080 = 49.12% | hit |
| Largest component share | above 99% | 168,573 / 169,832 = 99.26% | hit |
| Minimum conductance diameter cut | unique at 7 to 8 | 7 to 8, 87,691 / 1,348,918 = 0.0650 (next: 8 to 9, 0.0994) | hit |
| Maximum escape distance | 5 or 6 | 6 (shells 162,077 / 7,193 / 514 / 42 / 5 / 1) | hit |

All four forecasts hit. One tree needs six moves to leave S. At orders 25 and 26 the maximum was five.

The 7-to-8 cut is sharper than at 25 or 26: 0.065 here, against a runner-up of 0.099.

The [non-α forecasts](predictions27-nonalpha.md) are scored separately, once every leftover tree is decided.

## Complete non-α set: scored against predictions27-nonalpha.md

**Classification.**
- **After the two pinned stages:** 169,832 trees.
- **Stage 3** (`alpha_edge 27 20000 1 2048`): 55,804 solved.
- **Stage 4** (`alpha_edge 27 5000000 0 1 --style 63`): 1,731 solved.
- **SAT on the remaining 112,297** (`alpha_sat.py`, 900 s cap, 30 workers, 2026-12-15 04:03 to 17:47 EST):
  - 19,601 SAT, every labeling rechecked independently;
  - 92,275 UNSAT;
  - 421 timeouts.

**The 421 timeouts all have no α-labeling.**
- **332 are parity-blocked** (Brinkmann et al. 2012, Cor. 4.2). `alpha_sat_fast.py` with the prefilter off decides the same 332 by its sum-equation reachability pass.
- **The other 89** come back UNSAT under `alpha_sat_fast.py --no-prefilter`, in at most 31 s each. They are also UNSAT under `--no-prefilter --no-mirror`, in at most 54 s each.
- See [sat-speedups.md](../sat-speedups.md) for the soundness evidence for those encodings.

**Reconciliation.** 751,065,460 = 748,390,155 + 2,505,473 + 55,804 + 1,731 + 19,601 + 92,696. The 92,696 non-α trees are distinct.

**Mixed evidence.** As at order 26, the UNSAT results have no checked proof logs. The 89 hardest also rest on the new encodings.

**Data.** In ~/graceful25/alpha/full27:
- `nonalpha27.txt`, SHA-256 `c190e8f4a930e46a06116fb5548d9187356f0c226cc8df89d392660414e035eb`;
- `timeouts/`;
- `SHA256SUMS.post`.

**Scoring.** Frozen scorer built from `16940534`, without `--grade-leftovers`. Output is in `score_nonalpha/score.json`.

| Measure | Forecast | Order 27 | Verdict |
|---|---|---|---|
| Neighbor retention | 52.0% to 53.5% | 3,083,572 / 5,892,162 = 52.33% | hit |
| Largest component share | above 98.5% | 91,872 / 92,696 = 99.11% | hit |
| Minimum conductance diameter cut | unique at 7 to 8 | 7 to 8, 48,605 / 603,573 = 0.0805 (next: 6 to 7, 0.1035) | hit |
| Maximum escape distance | 5 or 6 | 6 (shells 87,667 / 4,620 / 372 / 32 / 4 / 1) | hit |
| Number of non-α trees | 85,000 to 100,000 | 92,696 | hit |

All five forecasts hit.
- **Count.** The ratio to order 26 is 1.592, against 1.578 from 25 to 26. It sits inside the forecast band of 1.46 to 1.72.
- **Escape distance.** It reached the top of its range. One non-α tree needs six moves, as in the leftover set.
- **Outside check.** No published order-27 count exists, so the count has none.
