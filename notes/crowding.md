# The crowding rule

Exploration, 2026-12-31. The rule was found by looking at orders 7–28, so its counts there are not a test. The theorem has a proof below, but nobody else has checked it yet. Novelty is unchecked.

## Where it came from

[degree_core.py](../analysis/degree_core.py) shrinks a blocked degree pattern ([predictions-degree.md](predictions-degree.md)) to a minimal core. It lets vertices take any degree of at least 1, smallest degrees first, as long as the pattern stays blocked. On all 882 blocked patterns at orders 7–18:
- no core contains a leaf;
- 750 cores are one hub adjacent to the whole other class, plus two non-leaves there;
- nearly all the others are one hub that misses t vertices of the other class, plus several non-leaves there: 4 or 5 for t = 1, and 6 for t = 2.

So the obstruction is a hub that nearly fills the other class, with too many non-leaves opposite it. For each t the largest number of non-leaves that is ever open grows slowly with the order, for t = 1 from 3 at order 7 to 7 at order 28.

## Statement

Let T be a tree with classes A (a vertices) and B (b vertices). Let v ∈ A be adjacent to all but t vertices of B, and let d_1 ≥ … ≥ d_b be the degrees in B.

- Budget(k, q) is the sum of the min(q, k) largest numbers in {0, …, k−1}.
- For a weight sequence w_1 ≤ w_2 ≤ …, E(w) is the sum of the multiset with d_i − 1 copies of each w_i, after deleting its t largest members.

**Theorem.** If T has an α-labeling, then at least one of these holds:
1. E(0, 0, 1, 2, 3, 4, …) ≤ Budget(a−1, t);
2. t ≥ 2, and E(0, 0, 1, 1, 2, 2, …) ≤ Budget(k, q) + Budget(a−1−k, t−q) for some 1 ≤ q ≤ t−1 and 1 ≤ k ≤ a−2.

**Case t = 0.** The theorem says d_3 = 1, so at most two neighbours of v are non-leaves and T is a caterpillar. This is the "only if" half of the Huang–Kotzig–Rosa theorem for diameter 4.

## Proof

Put s = f on the low class and s = m − f on the high class, with m = a+b−1. Then A takes 0..a−1, B takes 0..b−1, and the edge sums s(u)+s(y) are 0..m−1, once each. (If B is the low class the picture is the same.) Call s(u) the row of u ∈ A and s(y) the column of y ∈ B. Let v have row x.

**Three kinds of edge.** The b−t edges at v have sums in the window x..x+b−1. So exactly t other edges have sums in the window. Call them middle. The x edges with sum below x are low, and the a−1−x edges with sum above x+b−1 are high. A low edge has row below x. A high edge has row above x, since columns are at most b−1.

**Low edges.** Their sums total 0+…+(x−1), which is also the total of all rows below x. So the total of their columns is (total of rows below x) − (total of their rows). That is at most the total of the *skipped* rows, meaning rows below x that no low edge uses. A skipped row still has an edge, since T has no isolated vertex. That edge is not high, because high edges have rows above x, so it is middle.

**High edges.** Reverse both classes (row u to a−1−u, column h to b−1−h). The same argument bounds the total of b−1−h over high edges by the total of a−1−u over skipped rows above x.

**Counting skips.** Different skipped rows use different middle edges. So if q rows are skipped below x and q' above, then q+q' ≤ t. The two totals are at most Budget(x, q) and Budget(a−1−x, q').

**Cost of a column.** Charge each low edge its column h, and each high edge b−1−h. A vertex y ∈ B has at least d(y) − 1 edges not at v. Only t edges in all are middle and uncharged.

- *Both q, q' ≥ 1.* Then x and a−1−x are at least 1. Each charged edge at column h costs at least min(h, b−1−h). Over the b columns these minima are 0, 0, 1, 1, 2, 2, …
- *One of them is 0, say q = 0.* Then every low edge has column 0. So a charged edge at column h costs at least b−1−h when h ≥ 1, and at least 0 when h = 0. Over the columns these are 0, 0, 1, 2, 3, … Also Budget(a−1−x, q') ≤ Budget(a−1, t).

**Best arrangement.** For a given assignment of B to columns, the total cost is at least the sum of a multiset with d(y) − 1 copies of the weight at y, with its t largest members deleted. That sum equals Σ_{k≥1} max(0, N_k − t), where N_k is the number of copies with weight at least k. Every N_k is smallest at once when larger degrees get smaller weights. So the total cost is at least E(w). Comparing with the budgets gives 1 or 2. ∎

## Checks

[crowding.py](../analysis/crowding.py), function `split_one`, tries every vertex of both classes.
- It blocks no open degree pattern: 0 of the 3,304 open pairs at orders 7–18 and 0 of the 62,966 open pairs at orders 22–28 met in the residue study.
- It blocks none of the α trees at orders 17, 22, 24 and 28 that were run through it (47,885, 2,313, 13,616 and 167,371).

## How much it explains

| Order | residue | sieve blocks | crowding rule blocks | all proved rules, before | with crowding |
|---|---|---|---|---|---|
| 22 | 7,938 | 2,774 | 344 | 11.5% | 15.3% |
| 24 | 21,228 | 7,422 | 972 | 7.5% | 11.7% |
| 26 | 55,479 | 19,551 | 2,378 | 4.7% | 8.8% |
| 27 | 88,613 | 30,821 | 3,748 | 4.4% | 8.4% |
| 28 | 140,606 | 49,414 | 5,687 | 3.0% | 6.9% |

- **By pattern it looks better than it is.** At 28 it explains 3,380 of the 4,573 blocked patterns but only 5,687 of the 49,414 blocked trees (11.5%). The patterns it misses carry most of the trees.
- **It reaches none of the hardest 1%** at the orders above.
- **The gap is in the same place.** Every sieve-blocked residue tree at order 28 has a hub missing at most 6 vertices of the other class, and 84% miss at most 3. Having such a hub is not enough: many open trees have one too.

| Hub misses t, order 28 | 1 | 2 | 3 | 4 | 5 | 6 | 7–9 |
|---|---|---|---|---|---|---|---|
| blocked trees | 11,612 | 17,824 | 12,303 | 6,473 | 1,058 | 144 | 0 |
| open trees | 4,431 | 19,366 | 25,308 | 18,124 | 11,819 | 6,839 | 5,305 |

**What the proof throws away.** It uses only totals over low and high edges. The sums are also distinct at every prefix, each row and column has an exact degree, and the middle edges must fill exactly the sums at v's missing columns. A fuller accounting for each x (`sharp_one`) covered 12 of 60 sampled blocked trees at 28, so prefixes and the middle edges are where the rest must come from.
