# Why SAT times out: a parity obstruction

Provisional, from the first 29,296 of the 112,297 order-27 SAT inputs (snapshot 2026-12-15, ~/graceful25/branch-effort/sat27b.snap). It will be rechecked when the run completes.

## The observation

Timeouts cluster in a few degree patterns: 58 of 58, 53 of 53, 28 of 37 and so on. In each, every vertex of one colour class has odd degree and every vertex of the other has even degree. An example: one class has 11 vertices of degrees 4,4,2,2,2,2,2,2,2,2,2, and the other has 12 leaves, three vertices of degree 3 and one of degree 5. Every tree with maximum degree 4 in the snapshot (56) timed out, and every timeout has even diameter.

## The lemma ([parity_block.py](../analysis/parity_block.py))

Let T have n vertices, m = n − 1 edges, and odd-degree vertex set O. Suppose O is exactly one colour class C, with a = |C|. Suppose also that neither 0 + … + (a − 1) nor (n − a) + … + (n − 1) has the parity of m(m + 1)/2. Then T has no α-labeling.

Proof. An α-labeling gives the low class exactly the labels 0..|L| − 1. The differences are 1..m, so they sum to m(m + 1)/2. Mod 2, |f(u) − f(v)| ≡ f(u) + f(v), so that sum is ≡ Σ deg(v) f(v) ≡ Σ over O of f. C is either the low class or the high class, and both label sums have the wrong parity. ∎

This is not new. It is the parity property of Brinkmann et al. 2012, Section 4, Corollary 4.2, already recorded in [first-look.md](first-look.md#parity-property-brinkmann-et-al-sec-4-exact-statement-via-research-session-analysisparitypy) with a checker, [parity.py](../analysis/parity.py). The two implementations agree on all 36,903 order-25 non-α trees. What is new here is only that it accounts for the SAT timeouts. Gracious labelings avoid it because their classes do not get contiguous labels.

Since every edge has one end in C and C has only odd degrees, a ≡ m (mod 2). The two candidate sums differ by a(n − a). For even n that difference is odd, so one candidate always has the right parity and nothing is blocked. For odd n it is even, so a tree is blocked exactly when the low sum has the wrong parity. This explains why order 26 had no SAT timeouts while 25 and 27 do.

## Checks

- On all trees at orders 8–21 (from gen_layout), every parity-blocked tree is in the archived non-α list. Counts at odd orders 9–21: 1, 2, 3, 7, 13, 29, 57. There are none at even orders.
- No SAT result anywhere contradicts it. At order 25, 274 trees are blocked: all 39 timeouts, and 235 UNSAT that took 30,567 s in total. At order 27, all 632 blocked trees survived search stages 3–4, and none of the 329 run so far came back SAT.

## What it explains

| | blocked | timeouts | share of timeouts |
|---|---:|---:|---:|
| order 25, 900 s run | 274 | 39 of 39 | 100% |
| order 25, 4 h rerun | 39 | 3 of 3 | 100% |
| order 27, snapshot | 329 | 230 of 273 | 84% |

The 3 order-25 trees left open after 4 hours are blocked, so order 25 is fully decided: 36,903 non-α, matching Brinkmann et al. 2012. Among the blocked trees SAT did finish at order 27, all 99 needed more than 1 s and 79 more than 60 s. CDCL solvers are known to be weak at parity reasoning.

Pipeline consequence: test parity before search or SAT. At order 27 that removes 632 trees, most of which would otherwise burn the full 900 s SAT cap. The live run was left untouched; its remaining blocked trees will be classified after it ends. The other 43 timeouts so far are not parity-blocked and remain unexplained until the full results are in.
