# Do the degrees alone block the leftover trees?

Frozen 2026-12-31, before the test was run on any tree of order 19 or more.

**The question.** The proved rules decide 3.0% of non-α trees at order 28. Is the missing obstruction a sum condition, or does it depend on how the tree is joined up?

## Setup

T has classes L (a vertices) and H (b vertices), and m = a+b−1 edges. In an α-labeling f with L low, put s = f on L and s = m − f on H. L then takes 0..a−1 and H takes 0..b−1. The edge with difference d has s-sum m − d, so the edge sums are 0..m−1, once each. The j largest differences are the j smallest edge sums, and they total j(j−1)/2.

## Why this is not the test first proposed

The proposal was to bound the sum of the j largest differences for each j in turn. That can never block a tree.

- **Lower side.** Take a subtree with j edges and a', b' vertices in the two classes, so a'+b' = j+1. Give the highest degrees the smallest s in each class. By Chebyshev's sum inequality the edge sums total at most j(a'−1)/2 + j(b'−1)/2 = j(j−1)/2. So j edges with a total that small always exist.
- **Both sides, j = m.** The same inequality reversed puts the largest total at or above m(m−1)/2. So the exact range bound with distinct labels always contains the target.

Only gaps inside the range could block, and residue_modq.py found those for two trees in 220,739. What has force is imposing every j on one labeling at once.

## The test

Forget which vertex is joined to which and keep the degrees. An α-labeling gives a 0/1 matrix with a rows and b columns that has:
- exactly one 1 on each antidiagonal u+h = c, for c = 0..m−1;
- row sums equal to the degrees of L in some order, and column sums equal to the degrees of H in some order.

The antidiagonal condition is every top-j sum at once. If no such matrix exists, T has no α-labeling, so a block is a sound obstruction. The matrix need not be a tree, so a pass says nothing. The answer depends only on the two degree lists, so it is computed once per pair.

[degree_block.py](../analysis/degree_block.py) decides existence by SAT (Glucose 4) and checks every witness. Blocks are solver verdicts without proof logs.

## Forecasts for the residue at orders 22–28

Residue means UNSAT rows with reason `search`, as in [predictions-residue.md](predictions-residue.md). Cap 60 s per degree pair. A capped pair counts as not blocked.

| | Hit | Miss |
|---|---|---|
| H1 | blocked share at 28 is at least 0.25 | anything else |
| H2 | blocked share at 28 is at least the share at 22 | anything else |
| H3 | at every order 22–28, blocked trees have a lower median conflict count than open ones | anything else |

Grade each separately. H1 says degrees explain a good part of what the proved rules miss. H2 says that part does not fade the way the proved rules do. H3 says what the degrees miss is the harder part. If an α tree is blocked, the test is wrong and the study is void.

## Disclosure: seen before the freeze

- **Baseline, orders 13–18.** The bars were set after seeing this.

| Order | residue | blocked | share | median conflicts, blocked / open |
|---|---|---|---|---|
| 13 | 27 | 10 | 0.370 | 308 / 993 |
| 14 | 64 | 18 | 0.281 | 460 / 921 |
| 15 | 130 | 33 | 0.254 | 797 / 1,513 |
| 16 | 257 | 76 | 0.296 | 885 / 2,057 |
| 17 | 493 | 164 | 0.333 | 1,326 / 3,208 |
| 18 | 917 | 305 | 0.333 | see note |

- **Note on 18.** That file is an older test run. Its blocked and open medians both print as 5,000, so its conflict column is not used here.
- **Soundness so far.** No α tree is blocked among the 78,491 at orders 13–17. [degree_block_check.py](../analysis/degree_block_check.py), which uses no solver, gives the same answer for every degree pair of every tree on 4–13 vertices.
- **Orders 22–28.** Only the number of distinct degree pairs was counted (3,424 at 22 to 26,015 at 28), to size the run. Conflicts, diameters and leaf features of these trees were seen in earlier studies.

## Scorer

[degree_score.py](../analysis/degree_score.py). It also stops if any α row (orders 22–24 and 28 have them) is blocked.

- degree_block.py SHA-256 `107e9ad4c1016921bf7a258299ddb978ec376d49520ae6cc894e450de74a9900`
- degree_score.py SHA-256 `dc5437d4300ab871b3f38e44a2f1f42346e6a36087424401c4c060e7eaa73994`

## Addendum after an outside review (2026-12-31, before any order 22–28 outcome was read)

An outside review of b8b1af5 found the sieve sound and raised the points below. The test, the scorer, the forecasts and their bars are unchanged.

**Corrections to "Why this is not the test first proposed".**
- "That can never block a tree" was too strong. Two things are proved. First, some labeling brings the j smallest edge sums to a total of at most j(j−1)/2. Here the degrees must be those inside the chosen subtree, not the whole tree. Second, the total over all edges has its target inside its range. The upper side for j < m is not proved. The review found no range failure on the 300 trees it enumerated in full (orders 4–11).
- The *exact* total-sum test, which asks whether distinct labels can hit the target and not just bracket it, is a real obstruction. It was not ruled out. At orders 4–13 it blocks 9 degree pairs (1 at order 7, 1 at 9, 3 at 11, 4 at 13), and the sieve blocks all 9 among its 105. The sieve always contains it, since the antidiagonal condition fixes the total.

**Extras, reported but not scored** ([degree_extra.py](../analysis/degree_extra.py)):
1. Capped trees counted separately at each order.
2. H3's medians with capped trees in the open group, as scored, and with them dropped.
3. H3 inside groups matched on leaf count, maximum degree and diameter, with the number of groups that reverse. A raw H3 hit alone does not show that degrees explain difficulty.
4. The .meas files at 25–27 have no α rows, so the scorer's void check does nothing there. The α trees found by SAT at those orders are checked instead. One blocked α tree voids the study.

H1's bar of 0.25 sits just under the lowest baseline share (0.254), so it is a weak bar.

## Results (scored 2026-12-31)

Both frozen files ran unchanged (hashes match). All 79,852 degree pairs ran with no errors. Output is in `~/graceful25/residue/degree` (`N.keys`, `score.txt`, `extraN.txt`, `SHA256SUMS`).

| Order | residue | blocked | share | capped | share if every capped tree were blocked | top-1% share | median conflicts, blocked / open+capped |
|---|---|---|---|---|---|---|---|
| 22 | 7,938 | 2,700 | 0.340 | 74 | 0.349 | 0.075 | 6,247 / 7,661 |
| 23 | 13,015 | 4,156 | 0.319 | 353 | 0.346 | 0.107 | 6,885 / 9,526 |
| 24 | 21,228 | 6,259 | 0.295 | 1,163 | 0.350 | 0.047 | 7,611 / 12,757 |
| 25 | 34,466 | 9,318 | 0.270 | 2,881 | 0.354 | 0.012 | 5,836 / 15,498 |
| 26 | 55,479 | 12,975 | 0.234 | 6,576 | 0.352 | 0.005 | 6,056 / 21,070 |
| 27 | 88,613 | 17,797 | 0.201 | 13,024 | 0.348 | 0.002 | 6,349 / 26,527 |
| 28 | 140,606 | 23,538 | 0.167 | 25,876 | 0.351 | 0.001 | 6,561 / 31,660 |

| | Result | Why |
|---|---|---|
| H1 | **miss** | 0.167 at 28, under 0.25 |
| H2 | **miss** | 0.167 at 28 is below 0.340 at 22 |
| H3 | **hit** | the blocked median is lower at every order |

**Soundness.** The study is not void. None of the 189,077 α rows at 22–24 and 28 is blocked. Of 48,782 known α trees at 25–27, 47,445 have a degree pair that was run, and none of those is blocked.

**Reading, not scored.**
- **The cap spoils the trend.** Capped trees grow from 0.9% of the residue at 22 to 18.4% at 28. The true blocked share at 28 lies between 0.167 and 0.351. So the misses stand under the frozen rule, but the fall from 0.340 may be partly or wholly the 60 s cap. The data cannot say. The upper bound staying near 0.35 is not evidence that the capped trees are blocked.
- **Coverage still rises.** At order 28 the proved rules decide 4,357 non-α trees (3.0%). With the sieve that becomes 27,895 of 144,963 (19.2%). The added blocks are solver verdicts without proof logs.
- **H3 survives matching.** With equal leaf count, maximum degree and diameter, blocked trees are easier in 222 of 254 groups at order 28. At every order at least two thirds of groups agree. Dropping capped trees does not change H3.
- **It does not reach the hard tail.** Of the hardest 1% at 28, 0.07% are blocked. Capped trees in that tail are undecided.

**Next, if wanted.** Settle the capped pairs with a stronger encoding or a longer cap. That would be a post-hoc measurement of the true share. It cannot change H1 or H2.

## Capped pairs settled (2026-12-31, post hoc, does not change the scores)

The 725 capped degree pairs are all decided, and **all 725 are blocked**. So the decline in the scored table came from the 60 s cap.

| Order | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---|---|---|---|---|---|---|
| blocked | 2,774 | 4,509 | 7,422 | 12,199 | 19,551 | 30,821 | 49,414 |
| true share | 0.349 | 0.346 | 0.350 | 0.354 | 0.352 | 0.348 | 0.351 |
| top-1% share | 0.325 | 0.389 | 0.296 | 0.168 | 0.227 | 0.278 | 0.268 |

- **H1 and H2 stay misses.** The frozen rule counted capped pairs as not blocked. With the true shares both bars would have been met, H2 narrowly (0.351 against 0.349).
- **The share is flat.** It stays between 0.346 and 0.354 over seven orders while the residue grows 18-fold. This was seen after the fact, so it is a candidate pattern and needs its own frozen test.
- **Coverage.** At order 28 the proved rules decide 3.0% of non-α trees. With the sieve that becomes 53,771 of 144,963 (37.1%).
- **Correction to the results above.** "It does not reach the hard tail" was an artifact of the cap. Blocked trees are 26.8% of the hardest 1% at 28, against 35.1% overall, so they are only somewhat underrepresented there.
- **H3 still holds** with everything decided: the blocked median is lower at every order, and in 291 of 351 matched groups at 28.

**How.** [degree_sum.py](../analysis/degree_sum.py) (exact total sum, no solver) blocks 58. [degree_settle.py](../analysis/degree_settle.py) adds the total-sum equation as an automaton and a mirror symmetry break, and settles all but one of the rest. [degree_split.py](../analysis/degree_split.py) settles the last by cases on the hub's position.

**Checks.**
- degree_settle.py agrees with degree_block.py on all 4,197 pairs at orders 4–18 and on all 79,127 uncapped pairs at 22–28.
- The case split agrees on 30 of 30 known pairs.
- No known α tree is blocked (236,522 checked).
- For 667 of the 725, the block rests on the new encoding alone. No solver block has a proof log.

Final keys and scores are in `~/graceful25/residue/degree/final`.

## Proofs for every block (2026-12-31)

All 16,886 blocked degree pairs at orders 22–28 are now certified, which replaces the earlier statements here that the blocks have no proof logs.

- **16,735** have a solver proof that [rup_check.cpp](../analysis/rup_check.cpp) verified. That checker was written from scratch and shares no code with a solver. The longest proof has 2,370,652 steps.
- **150** have a total sum that no placement can reach. Two separate exact computations agree.
- **1** is proved in eight cases, by the position of its largest degree, each with its own checked proof. The mirror covers the other positions.

**What is still trusted.** The proofs show that the formulas have no solution. That each formula states the degree conditions rests on agreement between the two encodings (79,127 pairs), the solver-free enumeration through order 13, and the 236,522 known α trees that pass. The proof files were checked and then discarded; [degree_prove.py](../analysis/degree_prove.py) regenerates them. Results are in `~/graceful25/residue/degree/proof`.

**What follows.** The 49,414 blocked residue trees at order 28 are shown to be non-α without relying on the original solver verdicts. The other 91,192 still rest on those.
