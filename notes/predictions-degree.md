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
