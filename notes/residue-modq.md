# The sum equation mod q on the residue (exploration, 2026-12-16)

This is the unscored follow-up named in [predictions-residue.md](predictions-residue.md): does another linear invariant, such as the sum equation taken mod 3 or 4, block the residue trees? The residue is the non-α trees that no proved rule settles. No forecast was frozen for this, so nothing here is a hit or a miss. Rules it turns up are candidates.

## Method

In an α-labeling the low class takes the labels 0..λ and the high class takes λ+1..m, each label once. The edge values 1..m add to T = m(m+1)/2, and that sum equals Σ_high deg·f − Σ_low deg·f. For a modulus q, [residue_modq.py](../analysis/residue_modq.py) computes exactly which residues mod q each class's sum can reach over all bijections of its vertices onto its labels. It uses a DP over label-residue counts. A tree is blocked mod q if no pair of residues gives T mod q. That is a necessary condition, so a block is a proof.

The existing sum pass in alpha_sat_fast lets labels repeat. It only sees a mod-q obstruction when every weight deg − c shares the factor q, with c ∈ {0, 1}. The exact test also sees a class whose degrees all agree mod q at another residue.

Checks:
- q = 2 blocks all 1,033 parity-certified trees at orders 23, 25 and 27, and none of the first 3,000 searched trees at each of those orders. That is the parity lemma.
- No tree with an α-labeling is blocked for any q from 2 to 8. That covers all 21,706 SAT candidates at orders 22–24.
- Both choices of low class give the same answer on every tree, as the complement symmetry requires.

## Result

| Order | residue | blocked, q = 2..8 |
|---|---|---|
| 22 | 7,938 | 0 |
| 23 | 13,015 | 0 |
| 24 | 21,228 | 0 |
| 25 | 34,466 | 0 |
| 26 | 55,479 | 0 |
| 27 | 88,613 | 2 (q = 4, and so q = 8) |

A block needs every degree in each class to agree mod q (its "defect" is 0), and the residue almost never has that. Trees with defect 0 in the residue at 22–27:
- q = 3: 0, 0, 1, 0, 0, 3;
- q = 4: 0, 0, 0, 0, 0, 2.

The hardest trees are further from defect 0, not closer. At order 27 the mean mod-2 defect is 7.5 in the hardest 1% against 6.3 in the rest. The Spearman correlation of defect with log conflicts is about +0.35 for q = 2, 3 and 4. "Almost blocked" does not explain the difficulty.

**Answer to the question.** The sum equation mod 3 or 4 is not the missing invariant. Across all 220,739 residue trees at orders 22–27 it settles two.

## The two blocked trees: a mod-4 subdivision rule

Both are subdivisions S(T): every edge of a 14-vertex tree T is split once. The two T's have internal degrees 5,5,5 and 9,5, and the rest are leaves. One of them is hard: rank 82 of 88,613 at order 27, with 254,331 conflicts, about 12 times the median. The other ranks 80,385 with 5,079 conflicts.

**Lemma (candidate, proved below).** Let T be a tree on k vertices with every degree ≡ 1 (mod 4). If k ≡ 6 (mod 8), then S(T) has no α-labeling.

*Proof.*
1. S(T) has n = 2k − 1 vertices and m = 2k − 2 edges. One class is the k original vertices, and the other is the k − 1 subdivision vertices, all of degree 2.
2. By the complement symmetry f → m − f, take the original vertices as the low class, with labels 0..k−1. The subdivision vertices take k..2k−2.
3. Since deg ≡ 1 (mod 4), Σ_low deg·f ≡ Σ_{0}^{k−1} f = k(k−1)/2 (mod 4).
4. Σ_high 2f = 2·Σ_{k}^{2k−2} f = (k−1)(3k−2).
5. T = (k−1)(2k−1).
6. The sum equation then requires (k−1)(3k−2) − k(k−1)/2 − (k−1)(2k−1) = (k−1)(k−2)/2 ≡ 0 (mod 4), that is (k−1)(k−2) ≡ 0 (mod 8).
7. For even k this means k ≡ 2 (mod 8). Degrees ≡ 1 (mod 4) force k ≡ 2 (mod 4), because Σ deg = 2k − 2 ≡ k (mod 4). So the rule bites exactly when k ≡ 6 (mod 8). ∎

Relation to known results:
- HKR's subdivision theorem ([literature-hkr.md](literature-hkr.md)) is the mod-2 case: all degrees odd and k ≡ 0 (mod 4).
- This rule covers trees with k ≡ 2 (mod 4), which the mod-2 argument cannot reach, so the two rules do not overlap.
- The smallest instance, k = 6, is S(K_{1,5}). It has diameter 4, so HKR's diameter-4 theorem already covers it.
- At k = 14 (order 27) there are exactly three such T: the star K_{1,13} (diameter 4 after subdividing, already certified), and the two above. So order 27 is the first order where the rule decides something new. The next instances are at k = 22, order 43.

**Checks.**
- The exact DP agrees with the rule on 10 constructed cases at k = 10, 14 and 22. For example, the five k = 22 cases at order 43 are all blocked, and the two k = 10 cases are not.
- alpha_sat_fast finds S(double star 5,5) at k = 10 (order 19) α, which the rule allows.
- It finds the two k = 14 trees UNSAT by search.
- **Novelty is not claimed.** The argument is one line of the parity-lemma kind, and Brinkmann et al. 2012 or the HKR originals may state it. Check it in the interlibrary-loan copies.

## Candidate pattern, not a forecast

At order 27 every leaf lies in one bipartition class in 47% of the hardest 1% of the residue, against 13% of the rest. The same holds at 22 (54% against 15%) and 24 (42% against 14%). The median conflict ratio of those trees against the others is only 1.0 to 1.4, so this marks a heavy tail, not a harder typical case. It was noticed after looking, so it is a candidate. Scoring it needs a forecast frozen before order 28 is measured.

## Reproduce

```bash
cd analysis
python3 -B residue_modq.py ~/graceful25/residue/modq/in27 8   # one order per directory of N.meas symlinks
```

The output per order is in `~/graceful25/residue/modq/N.out`. Order 22 was run interactively and its printed line saved to the same place.
