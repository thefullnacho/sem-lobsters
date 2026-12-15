# Diameter 5: toward the next obstruction after diameter 4

Diameter-4 trees are settled: α exactly when the tree is a caterpillar (Stefanec 2009). At order 25, diameter 5 holds 4,290 of the 35,219 unexplained non-α trees, against only 108 hard α-trees, so it was the natural next target ([obstructions25.md](obstructions25.md)). A web search found no characterization of α-labelings at diameter 5. All diameter-5 trees are known to be graceful (Hrnčiar and Haviar 2001) and odd-graceful (Barrientos).

## Data

A diameter-5 tree is a central edge c1–c2. Each center carries forks (a neighbor with b ≥ 1 leaves) and z pendant leaves. Write a side as [fork leaf counts | z]. [diam5.py](../analysis/diam5.py) builds every diameter-5 shape on 7–26 vertices and marks non-α from the archived Brinkmann lists. That gives 131,583 shapes, 20,630 non-α; the order-25 count of 4,290 matches. Data: ~/graceful25/diam5/d5.pkl.

Non-α share by number of forks on the two sides, orders 20–26:

| forks (fewer, more) | trees | non-α |
|---|---:|---:|
| (1,1) | 4,142 | 0% |
| (1,2) | 16,256 | 10% |
| (1,3) | 17,304 | 23% |
| (1,5) | 6,681 | 56% |
| (1,8) | 359 | 98% |
| (2,2) | 11,469 | 1.4% |
| (2,6) | 1,585 | 24% |
| (2,8) | 109 | 93% |
| (3,3) to (5,5) | 14,996 | 0.0% |
| (3,7) | 114 | 25% |

Non-α is driven by imbalance: one center with a single fork, the other with many. At order 25, 3,941 of the 4,290 non-α trees have a single-fork side.

## An exact rule for one family (conjecture, checked through order 26)

**If c1 carries only a pendant 2-path, side [1|0], the tree has no α-labeling exactly when c2 has at least 3 forks, or at least 2 forks with at least 2 leaves each.**

There are 0 exceptions among all 4,484 such shapes on 7–26 vertices; 4,064 of them are non-α. At order 25 this covers 753 of the 4,290 diameter-5 non-α trees. It is the same pattern as Stefanec's diameter-4 rule, too many forks at one hub, shifted by the pendant path. It is not yet proved.

## Why there is no one-line rule

- Status depends on the full leaf profile of both sides. Fork count, leaf total, minimum and maximum together still leave 271 conflicting classes; only the full sorted profile has none.
- It is not monotone. Adding a leaf or a fork on the large side turns a non-α tree back into an α-tree 26,686 times out of 128,612 upward moves. More leaves give the labeling room, so this is a balance between the sides, not a "too many forks" cutoff.
- For a single-fork side [1|z1], the threshold moves with z1. For z1 = 0 and 1 the blocking profiles are roughly "the j-th largest fork has at least z1 + 4 − j leaves, for some j ≥ 2". But z2 also matters ((3,3) at z1 = 1 is α with z2 = 0 and non-α with z2 ≥ 1), and parity-type exceptions appear for larger z1.

## Next

1. Prove the [1|0] rule. It is the diameter-5 analog of the spider lemma and the cleanest target.
2. Fit the [1|z1] and [a|z1] families one at a time, using both z1 and z2.
3. Diameter-5 trees cost little SAT time (2,117 s of 150,105 s at order 25). A rule here is about explaining non-α, not speed.

## Proof attempt for the pendant-path rule (partial, 2026-12-15)

Setup. Write the tree as center c with forks w_1..w_s (b_j ≥ 1 leaves each, B = Σ b_j), z pendant leaves, and the pendant path c–p–q–r.
- The colour classes are X = {c, q} ∪ fork leaves, with |X| = x = B + 2, and Y = {p, r} ∪ forks ∪ c's leaves.
- Complementing (f ↦ m − f) swaps the low and high class, so assume X is low: X gets labels 0..x−1 and Y gets x..m.

**Step 1 (holds).** Let a = f(c) and ρ = f(r). The center c is adjacent to every vertex of Y except r, so its edges give every difference in x−a..m−a except the hole h = ρ − a. The other x edges (q–p, q–r and the B fork-leaf edges) must therefore give exactly three things:
- the small block S = {1..x−a−1}
- the big block G = {m−a+1..m}
- the hole h, which lies strictly between S and G

An edge with its difference in G has its X end labeled below a. An edge with its difference in S has its X end labeled above a. The X labels below a are a vertices, and those above a are x−a−1 vertices. Counting degrees (leaves 1, q 2) gives two facts:
- The hole edge's X end lies on the same side of a as q.
- The side without q is used exactly by its block.

**Step 2 (holds).** On the side without q, a sum argument forces the whole block onto one Y vertex. For example, if q is labeled above a, the a big edges have X labels 0..a−1 and Σ(u + d) = a·m, so every big edge ends at the Y vertex labeled m. These are fork-leaf edges, so that vertex is a single fork carrying all the low-labeled leaves. The same argument applies symmetrically to the small block with the vertex labeled x when q is below a. This is the spider lemma's forcing argument again.

**Step 3 (one subcase closed).** Take q above a, with the hole edge being q's own edge. Then every small edge must end at the Y vertex labeled x. That vertex is p or r, which have no leaves, so x − a − 1 ≤ 1 and every fork leaf hangs on the fork labeled m. That gives s = 1, so non-α follows for s ≥ 2 in this subcase.

**Open.** Two cases remain: the hole edge from a leaf on q's side, and the mirror case with q labeled below a. There, q's second edge leaves a slack f(q) − e (e is the hole edge's X label), and the small block can spread over several forks with labels x, x+1, …. The count needs a sharper argument than the sum bound to reach "≥ 3 forks, or 2 forks with ≥ 2 leaves". The α direction (s ≤ 2 with a 1-leaf fork) also needs an explicit construction; the witnesses in the archive can suggest one. Until both are done, the rule stays a conjecture, tested by the frozen order-27 forecast.
