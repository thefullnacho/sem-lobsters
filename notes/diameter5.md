# Diameter 5: toward the next obstruction after diameter 4

Diameter-4 trees are settled: α exactly when the tree is a caterpillar (Huang, Kotzig and Rosa 1982). At order 25, diameter 5 holds 4,290 of the 35,219 unexplained non-α trees, against only 108 hard α-trees, so it was the natural next target ([obstructions25.md](obstructions25.md)). A web search found no characterization of α-labelings at diameter 5. All diameter-5 trees are known to be graceful (Hrnčiar and Haviar 2001) and odd-graceful (Barrientos).

## Data

A diameter-5 tree is a central edge c1–c2. Each center carries forks (a neighbor with b ≥ 1 leaves) and z pendant leaves. Write a side as [fork leaf counts | z]. [diam5.py](../analysis/diam5.py) builds every diameter-5 shape on 7–26 vertices and marks non-α from the archived lists. That gives 131,583 shapes, 20,466 non-α; the order-25 count of 4,290 matches. Data: ~/graceful25/diam5/d5v2.pkl. Statistics below: [diam5_stats.py](../analysis/diam5_stats.py).

**Correction (2026-12-15).** The first version read `history.t4xfXA/N.input` as the non-α list at every order. At orders 22–24 that file is only the candidate set left after the solver stages ([history README](geometry/history/README.md)), so it overcounted. Every diameter-5 candidate there (1,630, 2,301 and 3,248 trees) was decided by `alpha_sat_fast.py --no-prefilter`: 17, 42 and 105 have α-labelings. That changed these figures:
- non-α total: 20,630 to 20,466;
- conflicting classes: 271 to 237;
- upward moves back to α: 26,686 of 128,612 to 25,750 of 126,920;
- the fork table: (1,2) 10.3% to 10.2%, (1,5) 55.7% to 55.4%, (2,6) 24.4% to 22.4%, (3,7) 25.4% to 22.8%.

The pendant-path family is unchanged: all 1,397 family candidates at 22–24 are UNSAT. The (3,3)-to-(5,5) row could not be reproduced as first written (14,996 trees); it is now defined as both fork counts in 3..5.

Non-α share by number of forks on the two sides, orders 20–26:

| forks (fewer, more) | trees | non-α |
|---|---:|---:|
| (1,1) | 4,142 | 0% |
| (1,2) | 16,256 | 10.2% |
| (1,3) | 17,304 | 23% |
| (1,5) | 6,681 | 55.4% |
| (1,8) | 359 | 98% |
| (2,2) | 11,469 | 1.4% |
| (2,6) | 1,585 | 22.4% |
| (2,8) | 109 | 93% |
| both in 3..5 | 14,366 | 0.0% |
| (3,7) | 114 | 22.8% |

Non-α is driven by imbalance: one center with a single fork, the other with many. At order 25, 3,941 of the 4,290 non-α trees have a single-fork side.

## An exact rule for one family (proved below)

**If c1 carries only a pendant 2-path, side [1|0], the tree has no α-labeling exactly when c2 has at least 3 forks, or at least 2 forks with at least 2 leaves each.**

There are 0 exceptions among all 4,484 such shapes on 7–26 vertices; 4,064 of them are non-α. At order 25 this covers 753 of the 4,290 diameter-5 non-α trees. It is the same pattern as the Huang–Kotzig–Rosa diameter-4 rule, too many forks at one hub, shifted by the pendant path. Proved below.

## Why there is no one-line rule

- Status depends on the full leaf profile of both sides. Fork count, leaf total, minimum, maximum and pendant leaves on each side together still leave 237 conflicting classes; only the full sorted profile has none.
- It is not monotone. Adding a leaf to a fork, a pendant leaf or a new one-leaf fork, on either side, turns a non-α tree back into an α-tree 25,750 times out of 126,920 upward moves. More leaves give the labeling room, so this is a balance between the sides, not a "too many forks" cutoff.
- For a single-fork side [1|z1], the threshold moves with z1. For z1 = 0 and 1 the blocking profiles are roughly "the j-th largest fork has at least z1 + 4 − j leaves, for some j ≥ 2". But z2 also matters ((3,3) at z1 = 1 is α with z2 = 0 and non-α with z2 ≥ 1), and parity-type exceptions appear for larger z1.

## Next

1. Done: the [1|0] rule is proved (below).
2. Fit the [1|z1] and [a|z1] families one at a time, using both z1 and z2.
3. Diameter-5 trees cost little SAT time (2,117 s of 150,105 s at order 25). A rule here is about explaining non-α, not speed.

## Theorem: the pendant-path rule (proof, 2026-12-15)

**Theorem.** Let T be a tree with a vertex c carrying s ≥ 1 forks w_1..w_s (fork w_j has b_j ≥ 1 leaves), z ≥ 0 pendant leaves, and a pendant path c–p–q–r. Then T has an α-labeling if and only if s = 1, or s = 2 and some fork has exactly one leaf.

These are exactly the diameter-5 trees with a [1|0] side; c and p are the two centers. The statement does not depend on z.

**Setup.**
- The colour classes are X = {c, q} ∪ fork leaves, with x = |X| = B + 2 where B = Σ b_j, and Y = {p, r} ∪ forks ∪ c's leaves.
- Labels run 0..m with m = n − 1. An α-labeling gives one class 0..|low| − 1. Complementing (f ↦ m − f) gives another α-labeling, so assume X gets {0..x−1} and Y gets {x..m}.
- *Mirror.* Sending X labels u ↦ x−1−u and Y labels y ↦ m+x−y maps each difference d to m+1−d. That is again an α-labeling of T with X low.

**Step 1.** Let a = f(c) and ρ = f(r). The center c is adjacent to every vertex of Y except r, so c's edges give every difference in {x−a..m−a} except h = ρ − a. The remaining x edges (q–p, q–r and the B fork-leaf edges) must give exactly:
- the small block S = {1..x−a−1}, with k = x−a−1 elements
- the big block G = {m−a+1..m}, with a elements
- the value h, which lies strictly between them

An edge (u, y) with u ∈ X, y ∈ Y and difference in G has u < a. One with difference in S has u > a. The X labels other than a split into a "low" labels below a and k "high" labels above a. Leaves have degree 1 and q has degree 2, so the edges with a low endpoint are G plus one extra edge if q is low, and similarly for high. The extra edge can only carry h. So the h-edge has its X end on q's side, and the other side is used exactly by its own block. By the mirror, which swaps S and G and sends a to x−1−a, assume q is high.

**Step 2 (low side).** The a low labels 0..a−1 are leaves, each with one G-edge. Summing, Σ y = Σ u + Σ d = a(a−1)/2 + (a·m − a(a−1)/2) = a·m. Since every y ≤ m, every one of these edges ends at the Y vertex labeled m, which is therefore one fork W* carrying all low leaves. (If a = 0 there are no low leaves and W* is not needed below: then every fork leaf is on the high side. In the case e = g, k = 1 forces a = x−2 = B ≥ 1, so W* exists.)

**Step 3 (high side).** The high side holds q (label g) and k − 1 leaves. Its k + 1 edge ends carry the k small edges and the h-edge, whose X label is e. Then Σ over small edges of (y − x) = g − e ≥ 0.

*Case h-edge = q's edge (e = g).* Every small edge has y = x. Since q's other edge is small, the vertex labeled x is p or r, which carry no leaves. So the high side has no leaves (k = 1), every fork leaf is on W*, and s = 1.

*Case h-edge from a leaf labeled e.* Both of q's edges are small and go to p and r, which have different labels, so g − e ≥ 1, i.e. e < g.
- (i) The N = e−a−1 leaves labeled below e need differences ≥ x−e+1, and S has exactly N such values. They take them all, and summing gives Σ(y − x) = 0, so they all end at the vertex labeled x.
- (ii) Let J = x−1−g be the number of leaves labeled above g. By induction on j = 1..J, the leaf labeled x−j takes difference j and ends at the vertex labeled x. Y labels are at least x, so a difference j needs an X end u ≥ x−j. The labels x−1..x−j+1 are leaves whose single edges already carry 1..j−1, so difference j must use u = x−j with y = x, and since x−j > g that vertex is a leaf, whose only edge this is.
- (iii) The middle part holds the leaves labeled e+1..g−1 (M − 1 of them, with M = g − e) and q twice, with differences x−g..x−e. Write d = x−e−M+i with i = 0..M. Leaf e+j needs i ≥ M−j, so all middle leaves need i ≥ 1. The M−1 middle leaves take M−1 of the M values with i ≥ 1, so q's two edges take i = 0 and the one remaining value, and q is adjacent to the vertex labeled x. Hence that vertex is p or r, and (i) and (ii) must be empty: e = a+1 and g = x−1.
- (iv) Now no middle leaf may end at x. By induction leaf e+j takes i = M−j+1 and ends at the vertex labeled x+1. That leaves q with i ∈ {0, 1}, so q is also adjacent to the vertex labeled x+1. If M ≥ 2, that vertex is a fork adjacent to q, which is impossible. So M = 1: the high side is exactly the h-leaf (label a+1) and q (label a+2).

So every fork leaf is either a low leaf on W* or the single h-leaf. The forks are W* and possibly the h-leaf's fork, which then has exactly one leaf. That gives s ≤ 2, and if s = 2 some fork has one leaf. This proves "only if".

**Construction ("if").**
- s = 1: T is a caterpillar, so it is α (Rosa).
- s = 2 with forks W1 (b leaves) and W2 (1 leaf), following the forced structure, with m = b+z+6:
  - W1's leaves get 0..b−1, c gets b, W2's leaf gets b+1, q gets b+2
  - p gets b+3, r gets b+4, W2 gets b+5, W1 gets m, and c's leaves get b+6..m−1
  - the differences are q: {1, 2}; c: {3} ∪ {5..z+6}; W2's leaf: 4; W1's leaves: {z+7..m}, which is exactly 1..m with X below Y
  - checked by computer for b, z < 40 ∎

**Checks.** An independent referee (2026-12-15) re-derived every step and found no gap. Its own exhaustive search agrees on all 128 family trees on 6–14 vertices (73 α, 55 not), and a permutation brute force agrees up to 10 vertices; that code is in ~/graceful25/diam5/referee. The rule also matches all 4,484 shapes of this family on 7–26 vertices with zero exceptions. The proof reuses the spider lemma's forcing idea: a block of extreme differences must pile onto one vertex. The frozen order-27 forecast ([predictions27-diam5.md](predictions27-diam5.md)) is now a check on the order-27 pipeline rather than on the rule. Novelty is not checked; the search found no α characterization at diameter 5.

**Adversarial review (2026-12-15).** A separate session, given the statement only, tried to refute or locate the rule. Its full report is [adversarial/pendant-path.md](adversarial/pendant-path.md) (merged from branch `claude/pendant-adversary-d6bdb4`, commit ed3d889). Verdict: survived.
- Its own decider, written from scratch and validated on all 13,187 trees up to 15 vertices, agrees exhaustively on all 1,194 family shapes on 6–21 vertices, and on 27 decided random cases at orders 25–33.
- At order 22 its search left 16 claimed-non-α shapes undecided. Both alpha_sat.py and alpha_sat_fast.py (prefilter off, so the theorem is not used) prove all 16 UNSAT in under 0.5 s each; inputs and outputs are in ~/graceful25/diam5/adv22. So order 22 is now exhaustive as well, with SAT as a second, structurally different decider.
- Every α-labeling of every family tree up to 13 vertices (over 470,000) has the structure the proof says is forced.
- Literature: 11 searches found no prior statement and nothing contradicting the rule. The nearest result, Shiue and Lu 2012 Thm 2.3, needs a central vertex, and these trees have a central edge. Rosa 1967, Huang–Kotzig–Rosa 1982 and Bermond–Sotteau 1976 were not seen in the original, so this is not a novelty claim. Five secondary sources restating Rosa and HKR were read afterwards; none implies or contradicts the rule ([literature-hkr.md](literature-hkr.md)).
- It found one written gap, Step 3 (ii), which was true but not argued, and minor wording issues. (ii), the wording of (iii) and the a = 0 edge case are now written out above.
