# Graceful counts and search effort

[Fang (2010), Section 3](https://arxiv.org/html/1003.3045v2) reports first-stage and fallback counts through 35 vertices with gaps in the table. At 25 vertices the fallback handled 1,218 of 104,636,890 trees. The paper gives aggregate counts. We do not have Fang's specific fallback trees.

[Anick (2016), Table 2 and Eq. 16](https://doi.org/10.1016/j.dam.2015.05.031) models the log count of graceful labelings up to 16 edges in detail. The predictors are log symmetry counts for leaves and interior vertices, the numbers of leaves and degree-two vertices, and a quadratic degree sum Q. The reported R² of 0.974 at 16 edges describes a fit to counts, a different outcome from search time. The [public Prüfer code collection](https://github.com/IgorBlokhin/Graph-Theory/tree/main/data) lists 3 to 12 vertices. No external certificate data were imported.

## A small exact comparison

Take a path A-B-C-D and attach the indicated numbers of leaves. Counts identify swaps of leaves sharing a parent, retaining complementary labelings. The path of non-leaves has unequal end fans so no reversal preserves the shape. All three trees have 17 vertices and 16 edges.

| Leaves at A, B, C, D | Graceful | Super edge-magic |
|---|---:|---:|
| 2, 2, 2, 7 | 6,886 | 4,484 |
| 2, 1, 3, 7 | 12,592 | 3,318 |
| 2, 3, 1, 7 | 7,284 | 3,000 |

The last two have the same degree multiset, the same sibling permutation factor and trivial remaining symmetry. Hence all five predictors agree. The count differs with the placement of the three-leaf parent relative to the seven-leaf end. This is an exploratory example of information lost by those predictors. It neither tests the full regression nor establishes a general direction for moving a leaf.

Run `node analysis/spine_counts.js`. Both counters enumerate all ordered distinct spine labels. One places the unused vertex labels in ascending order. The other fills the required edge values in descending order. For SEM the first required sum W satisfies 16W + 120 = 136 + sum of (degree minus one) times the spine labels, using vertex labels 0 through 16. Shifting to 1 through 17 preserves consecutiveness. Neither search uses a time cap or sampled assignments.
