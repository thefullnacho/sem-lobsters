# The crowding rule

Exploration, 2026-12-31. The rule was found by looking at orders 7–28, so its counts there are not a test. The theorem has a proof below. An outside reviewer went through it line by line the same day, found the statement correct, and asked for two repairs to the write-up, both made here. Novelty is open: the t = 0 case is known, and the review found no published statement for t ≥ 1 but did not read every source in full (see the end).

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

**Case t = 0.** Both budgets are 0, so the theorem forces d_i = 1 for every i ≥ 3. Hence at most two neighbours of v are non-leaves and T is a caterpillar. This is the "only if" half of the Huang–Kotzig–Rosa theorem for diameter 4.

## Proof

Put s = f on the low class and s = m − f on the high class, with m = a+b−1. Then A takes 0..a−1, B takes 0..b−1, and the edge sums s(u)+s(y) are 0..m−1, once each. This holds whichever class is low: if A is low, s = f on A and m − f on B; if B is low, s = m − f on A and f on B. Either way A gets 0..a−1, B gets 0..b−1, and an edge with difference d has sum m − d. So A can always supply the rows, and the rest of the proof does not ask which class was low. Call s(u) the row of u ∈ A and s(y) the column of y ∈ B. Let v have row x.

**Three kinds of edge.** The b−t edges at v have sums in the window x..x+b−1. So exactly t other edges have sums in the window. Call them middle. The x edges with sum below x are low, and the a−1−x edges with sum above x+b−1 are high. A low edge has row below x. A high edge has row above x, since columns are at most b−1.

**Low edges.** Their sums total 0+…+(x−1), which is also the total of all rows below x. So the total of their columns is (total of rows below x) − (total of their rows). That is at most the total of the *skipped* rows, meaning rows below x that no low edge uses. A skipped row still has an edge, since T has no isolated vertex. That edge is not high, because high edges have rows above x, so it is middle.

**High edges.** Reverse both classes (row u to a−1−u, column h to b−1−h). The same argument bounds the total of b−1−h over high edges by the total of a−1−u over skipped rows above x.

**Counting skips.** Different skipped rows use different middle edges. So if q rows are skipped below x and q' above, then q+q' ≤ t. The two totals are at most Budget(x, q) and Budget(a−1−x, q').

**Cost of a column.** Charge each low edge its column h, and each high edge b−1−h. Middle edges are not charged.

*Count.* There are a+b−1 edges and b−t of them are at v, so a−1+t are not. Exactly t of those are middle, which leaves a−1 charged edges. In detail, y ∈ B has d(y) − 1 edges off v if it is adjacent to v, and d(y) if v misses it. So the edges off v include at least d(y) − 1 at every y.

*Lower bound.* Suppose each charged edge costs at least the weight of its column, and weights are nonnegative. The charged cost is then at least the sum of the a−1 smallest weights among all a−1+t edges off v, that is, the full multiset with its t largest members deleted. Keep only d(y) − 1 copies at each y. That is a submultiset, and deleting the t largest from a submultiset of nonnegative numbers cannot give a larger sum. So the charged cost is at least the sum of the multiset with d(y) − 1 copies of the weight at y, with its t largest deleted. This is slightly wasteful, because the t extra edges at missed vertices are dropped. Counting them on the t cheapest columns is also sound, but it blocked no further pattern or tree at orders 7–18 or 22–28, so the simpler form is kept.

The weights are as follows.

- *Both q, q' ≥ 1.* Then x and a−1−x are at least 1. Each charged edge at column h costs at least min(h, b−1−h). Over the b columns these minima are 0, 0, 1, 1, 2, 2, …
- *One of them is 0, say q = 0.* Then every low edge has column 0. So a charged edge at column h costs at least b−1−h when h ≥ 1, and at least 0 when h = 0. Over the columns these are 0, 0, 1, 2, 3, … Also Budget(a−1−x, q') ≤ Budget(a−1, t).

**Best arrangement.** For a given assignment of B to columns, the lower bound above equals Σ_{k≥1} max(0, N_k − t), where N_k is the number of copies with weight at least k. Every N_k is smallest at once when larger degrees get smaller weights. So the total cost is at least E(w). Comparing with the budgets gives 1 or 2. ∎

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
- **It only bites when the hub misses 0, 1 or 2.** At order 28 it blocks 2,827 patterns with t = 0, 489 with t = 1, 64 with t = 2 and none beyond. But 40% of the sieve-blocked trees have t ≥ 3.
- **The gap is in the same place.** Every sieve-blocked residue tree at order 28 has a hub missing at most 6 vertices of the other class, and 84% miss at most 3. Having such a hub is not enough: many open trees have one too.

| Hub misses t, order 28 | 1 | 2 | 3 | 4 | 5 | 6 | 7–9 |
|---|---|---|---|---|---|---|---|
| blocked trees | 11,612 | 17,824 | 12,303 | 6,473 | 1,058 | 144 | 0 |
| open trees | 4,431 | 19,366 | 25,308 | 18,124 | 11,819 | 6,839 | 5,305 |

**What the proof throws away.** It uses only totals over low and high edges. The sums are also distinct at every prefix, each row and column has an exact degree, and the middle edges must fill exactly the sums at v's missing columns. A fuller accounting for each x (`sharp_one`) covered 12 of 60 sampled blocked trees at 28, so prefixes and the middle edges are where the rest must come from.

## Outside review (2026-12-31)

- **Verdict.** The theorem is provable as stated. The repairs asked for were the edge count in "Cost of a column" and the sentence on which class is low.
- **On the second repair.** The review suggested passing to the complementary labeling. That works, but it is not needed, because the change of variable already treats both cases alike. The text now says so.
- **Counterexample search.** It reports no α tree blocked among all trees through order 14, nor among built trees with a hub missing 1 to 5 vertices, up to order 28. It also checked the proof's intermediate claims on α-labelings of 2,118 trees through order 13. It used the repository's `split_one`, and it compared that code with the statement by reading.
- **t = 0.** It agrees with the diameter-4 rule on every diameter-4 tree through order 13.
- **Relation to the pendant-path theorem.** The review found pendant-path trees that crowding does not block. In our counts crowding blocks some of that family (300 of 1,530 at order 28), so neither rule contains the other.
- **Literature.** No statement of the t ≥ 1 bound was found. Still to read in the original: Shiue and Lu, Ars Combinatoria 103 (2012), which gives sufficient conditions for having no α-labeling; Huang, Kotzig and Rosa 1982; Rosa 1967.
