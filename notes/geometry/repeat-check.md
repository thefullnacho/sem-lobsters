# The seven-branch observation at order 25

The [order-26 exploration](subtract26.md) suggested a rule. Every tree at least four single-leaf moves from an α tree has a vertex with at least seven identical branches of size two or larger. The rule was chosen after examining order 26. We checked it unchanged against the completed order-25 baseline. This comparison is separate from the two frozen forecasts for order 27.

| Non-α population | 25 vertices | 26 vertices |
|---|---:|---:|
| Total | 36,903 | 58,241 |
| Seven or more repeated branches | 1,351 | 2,924 |
| At least four moves from α | 17 | 25 |
| Deep trees satisfying the rule | 17 | 25 |
| Maximum original distance among trees outside the family | 3 | 3 |
| Minimum diameter cut outside the family | 6 to 7 | 7 to 8 |

Sixteen of the 17 have nine to twelve identical two-edge legs. The last has eight identical forks, each consisting of a child of the hub with two leaf children. Only 17 of the 1,351 order-25 trees matching the rule were deep. The rule identifies a small set of candidates. It does not establish depth or absence of an α-labeling.

The [baseline](predictions27-nonalpha.md) includes 39 timeouts by subtraction. All 39 have a known α neighbor. We repeated the distance calculation treating all 39 as exits instead. Every other distance stayed the same. The same 17 canonical tree keys reached depth four or five in both calculations. Since adding exits can only shorten distances, the deep set is unchanged for any intermediate assignment of those timeouts.

For this check we counted rooted components directly. For each possible hub, remove it and encode each remaining component from its former point of attachment, recursively sorting the child encodings. Discard singleton components. Count the largest multiplicity of a single encoding at a single hub. This independently checks the specialized branch detector used at 26. Geometry uses the same saved neighbor maps. Distance to α is measured before filtering, while cuts use the induced set after filtering.

[Output](repeat-check.txt) and [script](../../analysis/leaf_repeat_check.py). From the repository root, with the archived maps built as in the [geometry instructions](README.md), run

```sh
python3 analysis/leaf_repeat_check.py ~/graceful25/alpha ~/graceful25/geometry
```

## Order 27 (2026-12-15): the rule fails once

The rule was tested unchanged on the complete order-27 non-α set: 92,696 trees, with depths as scored in [results27.md](results27.md). There are 37 trees at depth 4 or more.
- **36 satisfy the rule.**
- **One does not:** key 16212962149046888, at depth 4. It is a diameter-4 hub of degree 10, with 6 forks (each a child with two leaf children) and 4 two-edge legs. Its largest group of identical nontrivial branches is the 6 forks.

The deepest trees still lean heavily on repeated branches, but "at least seven" is not a law. The threshold was chosen after looking at order 26, and this is the first order it was not fitted to. The tree is diameter 4 and not a caterpillar, so it has no α-labeling by Huang–Kotzig–Rosa.

Check: `features()` from `analysis/branch_effort.py` on the depth ≥ 4 rows of ~/graceful25/inv27/27.csv.
