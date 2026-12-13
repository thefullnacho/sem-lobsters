## 2026-12-13

Added explicit odd-graceful and super edge-magic constructions for T(a), a ≥ 2, in [the proof](notes/T_a_labelings.md). Checked vertex labels and edge values for a = 2 through 1000. The prior alpha-deficit result separates these properties on the whole family.

The broader two-hub classification remains open. Next, vary the four-leaf hub size and test when both constructions extend by adding leaves.

## 2026-12-13 independent check

Run `python3 analysis/check_t_a.py` to check the published seed table against a tree rooted at x. Both constructions passed for a = 2 through 1000, including the full super edge-magic edge permutation and constant total. Swapping x and B failed in both rows as expected. This covers the two constructions only. The alpha-deficit result uses the separate checks in first-look.md.
