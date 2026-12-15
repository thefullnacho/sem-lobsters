# Order 26: every tree decided for alpha

All 279,793,450 free trees on 26 vertices are now decided for alpha-labelings.

| Stage | Trees | Result |
|---|---:|---:|
| alpha_edge stages 1-2 (notes/alpha-pipeline.md) | 279,793,450 | 279,700,420 alpha |
| longer alpha_edge pass (c3.bin) | 93,030 | 17,039 alpha |
| Brinkmann-order stage 3 (c4.bin) | 75,991 | 3,840 alpha |
| SAT, analysis/alpha_sat.py (left4.sat) | 72,151 | 13,910 alpha, 58,241 non-alpha |
| **Total** | **279,793,450** | **279,735,209 alpha, 58,241 non-alpha** |

So 58,241 order-26 trees have no alpha-labeling, about 1 in 4,804. This reproduces Brinkmann, Crevals, Mélot, Rylands and Steffen (2012) exactly, including the split by maximum degree (notes/literature.md). The count is not new. What is new here is a per-tree certificate or SAT decision and the speed.

Every non-alpha tree still has odd-graceful and SEM labelings from the per-problem fallback solvers (fallback_labels.txt). Graceful labelings for them at order 26 were not produced in this pipeline.

## The SAT run

72,151 trees, 30 workers, 07:49 to 10:35 (2 h 46 min wall, 82.7 CPU hours). No tree was left undecided. Most finished in seconds. The slowest 15 took 392 to 917 s, and all of them were UNSAT. Proving absence is the hard direction.

The 600 s cap did not apply in this run: pysat's CaDiCaL raises NotImplementedError on interrupt, so 12 trees ran past the cap to completion (logged in left4.sat.err). The results are unaffected. alpha_sat.py now runs each tree in a child process and kills it at the cap.

## Checks

- All 13,910 SAT labelings re-checked by separate code (bijection onto 0..25, differences 1..25, a threshold separating every edge), on top of the check alpha_sat.py runs before printing.
- Agreement with Brinkmann's exact outcomes on every tree of the 1,500 sample that both decided: 1,233 of 1,233.
- All 1,801 diameter-4 non-caterpillars, which have no alpha-labeling by Huang, Kotzig and Rosa (1982), came out UNSAT.
- The non-alpha count matches Brinkmann et al. (2012) in total and in every maximum-degree class, an independent check from a different method. No DRAT proofs were logged.

## Shape of the 58,241

Pendant 2-paths at the top hub (8 includes more):

| Legs | alpha | non-alpha |
|---:|---:|---:|
| 0 | 2,337 | 19,967 |
| 1 | 1,600 | 7,764 |
| 2 | 1,724 | 6,194 |
| 3 | 1,824 | 5,711 |
| 4 | 2,235 | 5,705 |
| 5 | 2,277 | 5,601 |
| 6 | 1,425 | 4,406 |
| 7 | 483 | 2,193 |
| 8+ | 5 | 700 |

These are the 72,151 trees the heuristic left, not all order-26 trees. Among them, the share with an alpha-labeling rises from 10% with no legs to 29% at five legs, then falls: 24% at six legs, 18% at seven, 0.7% at eight or more. That fits the spider obstruction in notes/spiders.md.

By diameter, non-alpha trees concentrate at short diameters (all 1,801 at 4, 99% at 5, 90% at 6), and the alpha share rises toward half from diameter 10 up.

## Files

In ~/graceful25/alpha/full26: left4.sat (outcome; seconds; labels in input vertex order or -; tree), left4.sat.err, sat_all.start, and SHA256SUMS updated.

## Eight or more legs across the full order

The 705 cases above exclude earlier successes. Searching all four certificate files and the SAT output gives 719 distinct trees with eight or more pendant two-edge paths at one vertex. Here the hub means the vertex carrying those legs, regardless of degree ties.

**All 19 verified positives have exactly eight legs and just one other branch.** That branch contains nine vertices. Fourteen positives came from earlier stages (10, 2, 2, 0 respectively), and five from SAT.

| Branches left at the hub after removing eight legs | Verified α | SAT UNSAT | Total |
|---|---:|---:|---:|
| One | 19 | 267 | 286 |
| Two or more | 0 | 433 | 433 |

Splitting by exact leg count instead, eight legs gives 19 positives and 585 UNSAT. Nine through twelve legs give respectively 95, 16, 3 and 1 UNSAT, with no positives. The negatives still need proof logs. This is an order-26 observation.

### Counting every shape

Two different hubs with eight legs each would require at least 34 vertices. Remove eight legs from the unique qualifying hub and mark that vertex as root. The legs are interchangeable. Reattaching eight to any rooted ten-vertex tree recovers a unique shape, even if more legs remain. The same reasoning works for larger cutoffs. The checker counts rooted trees by building unordered collections of rooted branches, giving 719 rooted trees of size ten. If the marked root has only one child, deleting it leaves an arbitrary rooted tree of size nine, giving 286 possibilities.

[Checker](../analysis/eight_legs.py) compares canonical rooted shapes for duplicates and checks each positive for a permutation, all differences, and separation across every edge. [All 19 witnesses](eight-legs.csv) use the labels themselves as vertex names. Each pair is an edge. Parentheses encode the remaining rooted tree with sorted child codes.

Run from the repository root with NumPy 2.

```sh
python3 analysis/eight_legs.py ~/graceful25/alpha/full26 | cmp - notes/eight-legs.csv
```
