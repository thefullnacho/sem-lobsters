# Frozen forecast: one-sided trees in the hardest residue (order 28)

Frozen 2026-12-16, before any order-28 measurement exists. The pattern came from looking at orders 22–27 ([residue-modq.md](residue-modq.md#candidate-pattern-not-a-forecast)), so those orders are the baseline, not a test. The only test is a new order.

**Scorer.** [leafside_score.py](../analysis/leafside_score.py), SHA-256 `92289375…710a`. It reads `28.meas` written by [residue_measure.py](../analysis/residue_measure.py), SHA-256 `c253315a…a8a1`, unchanged from [predictions-residue.md](predictions-residue.md), with the same 600 s cap. The input is the complete order-28 non-α list. Neither file changes after this commit; a change means a new study with its own freeze.

**Definitions.** The full definitions are in the scorer's docstring. In short:
- The residue is the non-α trees that the proved rules leave to search.
- A tree is one-sided if all its leaves lie in one class of its bipartition.
- The hardest 1% are the residue trees with the most solver conflicts.
- s_top is the one-sided share in the hardest 1%, and s_rest is the share in the rest.
- r_med is the median conflicts of one-sided residue trees over the median of the others.

## Forecasts for order 28

| | Hit | Miss |
|---|---|---|
| G1 | s_top ≥ 0.30 | anything else |
| G2 | s_top ≥ 2.5 · s_rest | anything else |
| G3 | r_med > 1.0 | anything else |

Grade each one separately. The note's claim is that one-sided trees make up the heavy tail of the residue's difficulty (G1, G2), and are at least slightly harder in the middle too (G3).

## Disclosure: everything seen before the freeze

The thresholds were chosen after seeing s_top and s_rest at orders 22, 24 and 27, and the one-sided medians at all six orders. Then the frozen scorer was run on 22–27 to check that it reproduces those numbers. That run was the first look at s_top for 23, 25 and 26. The thresholds were not changed after it.

| Order | residue | s_top | s_rest | ratio | r_med | G1 | G2 | G3 |
|---|---|---|---|---|---|---|---|---|
| 22 | 7,938 | 0.538 | 0.147 | 3.66 | 0.994 | hit | hit | miss |
| 23 | 13,015 | 0.496 | 0.141 | 3.52 | 1.055 | hit | hit | hit |
| 24 | 21,228 | 0.418 | 0.140 | 2.98 | 1.244 | hit | hit | hit |
| 25 | 34,466 | 0.316 | 0.143 | 2.22 | 1.281 | hit | miss | hit |
| 26 | 55,479 | 0.452 | 0.135 | 3.36 | 1.386 | hit | hit | hit |
| 27 | 88,613 | 0.467 | 0.130 | 3.60 | 1.336 | hit | hit | hit |

On the baseline, G1 holds at 6 of 6 orders, G2 at 5 of 6 and G3 at 5 of 6. Order 25 is the weak point for both G1 and G2. These are not easy bars.

**What it needs.** Order 28 has to be classified first: every order-28 tree decided α or non-α, then residue_measure.py run on the non-α list. That is a large compute run, and none is scheduled. Until it exists this forecast stays open.

## Result (scored 2026-12-16)

The scorer ran unchanged (hash 9228937505…710a) on `~/graceful25/alpha/full28/28.meas`, which is described in [predictions-residue.md](predictions-residue.md#order-28-scored-2026-12-16).

| Order | residue | s_top | s_rest | ratio | r_med | G1 | G2 | G3 |
|---|---|---|---|---|---|---|---|---|
| 28 | 140,606 | 0.286 | 0.128 | 2.23 | 1.276 | **miss** | **miss** | **hit** |

The heavy-tail claim failed at 28. One-sided trees are 28.6% of the hardest 1%, under the 30% bar, and 2.2x their share elsewhere, under the 2.5x bar. They are still overrepresented, at more than twice their share, but by less than the forecast said. The milder claim, a higher median, held. Order 28 looks like order 25 (0.316, 2.22), the baseline's weak point. Over 22–28 the top-1% share falls from 0.54 to 0.29, with 26 and 27 as a bounce. The pattern is real but fading, not a fixed law of the tail.
