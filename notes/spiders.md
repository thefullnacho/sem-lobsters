# Length-2 spiders and alpha-labelings

Follow-up to notes/leftovers26.md. The order-26 trees that 300 s of exact alpha search could not settle mostly have one hub carrying many pendant 2-paths (hub - middle - end). This note studies that shape directly.

## The shape in the unresolved trees

Count the pendant 2-paths k at the highest-degree vertex of each of the 453 trees rerun at 300 s (t453.out):

| k at top hub | alpha | deficit 1 | deficit 2 | unresolved |
|---:|---:|---:|---:|---:|
| 0 | 2 | 14 | 1 | 1 |
| 1 | 3 | 6 | 1 | 2 |
| 2 | 6 | 20 | 0 | 1 |
| 3 | 9 | 17 | 3 | 6 |
| 4 | 17 | 43 | 0 | 14 |
| 5 | 23 | 49 | 0 | 39 |
| 6 | 10 | 27 | 0 | 62 |
| 7 | 3 | 5 | 0 | 51 |
| 8 | 0 | 0 | 0 | 15 |
| 9 | 0 | 0 | 0 | 3 |

From k = 6 up, unresolved is the majority outcome. A typical unresolved tree is the hub, six or seven 2-paths, a leaf or two, and one larger branch (analysis/spider_shape.py prints these).

## A proof: legs plus leaves are never alpha

**Claim.** Let T be a hub with k >= 3 pendant 2-paths and any number l of pendant leaves. Then T has no alpha-labeling.

**Proof.** Complementing an alpha-labeling (f -> m - f) gives another one, so take the hub in the lower class. The lower class is the hub and the k ends, so in an alpha-labeling it holds exactly the labels 0..k and the upper class (middles and leaves) holds k+1..m, with m = 2k + l. Let a be the hub label. The hub edges give the values k+1-a .. m-a, so the k leg edges (middle - end) must give exactly {1..k-a} together with {m-a+1..m}.

- a = 0: the ends are labelled 1..k and the leg values are 1..k. Value 1 forces end k and middle k+1. Value 2 needs an end of at least k-1, so end k-1, and again middle k+1. Contradiction.
- a >= 2: value m needs labels 0 and m, so end 0 and middle m. Value m-1 then needs end 0 with middle m-1, or end 1 with middle m. Both are used up: an end has one edge, and middle m has only its hub edge left, which carries m - a, not m - 1. Contradiction.
- a = 1: end 0 with middle m gives value m, and the remaining values 1..k-1 are made by ends 2..k and middles k+1..m-1. Value 1 forces end k and middle k+1. Value 2 forces end k-1 and middle k+1 again, which needs k-1 >= 2. Contradiction for k >= 3.

For k = 2 the a = 1 case goes through, and these trees are alpha. Brinkmann's exact search agrees on every case run (k = 2..8, l = 0..5, and every tail row below). The pure case (no leaves) follows from the Rosa-Širáň comet theorem, and k = 3 is Huang, Kotzig and Rosa (1982). The version with leaves was not found stated in the sources read (notes/literature.md).

Exact alpha-deficits with no tail (l = 0..5 all give the same value):

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| deficit | 0 | 1 | 1 | 1 | 2 | 2 | 2 | 3 |

(k = 9 only for l = 0; larger k hit the 30 s cap.) The steps fall every three legs: deficit = floor(k/3). This is a known theorem, not new. These trees are the m-comets, and Rosa and Širáň (1995) proved their alpha-deficit is floor(m/3). See notes/literature.md.

## How much tail buys alpha back

Add one pendant path of length t at the hub, giving S(k, l, t). Exact deficit from analysis/spider_family.py (Brinkmann, 30 s cap, n <= 26, T = cap reached):

```
            t = 0 1 2 3 4 5 6 7 8 9 ...
k=2 l=0  0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
k=3 l=0  1 1 1 1 1 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0
k=4 l=0  1 1 1 1 1 1 1 1 1 0 1 0 1 0 0 0 0 0
k=5 l=0  1 1 2 1 1 1 1 1 1 1 1 1 1 T T 0
k=6 l=0  2 2 2 2 2 1 1 1 1 1 1 T T T
k=7 l=0  2 2 2 2 2 2 T 1 T T T T
k=8 l=0  2 2 3 2 2 T T T T T
k=9 l=0  3 T T T T T T T
```

For k >= 7 Brinkmann mostly hits the cap. No tail up to order 26 gives alpha for k >= 6. The full table, with l = 1, 2, is in family.csv.

Leaves at the hub (l = 1, 2) do not move the threshold. The first tail length that gives alpha, after which only parity exceptions remain:

| k | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| first alpha tail t* | 3 | 5 | 9 | 15 |

**Conjecture.** t*(k) = k^2 - 3k + 5, with t* + 1 (and for k = 4 also t* + 3) still non-alpha. The differences 2, 4, 6 fit, but four points is thin, and k = 6 needs order 36 to test.

The capped edge-first solver (alpha_edge, style 63) agrees on every alpha case it found up to order 31, finds none for k >= 6 up to order 31, and for k = 5 only S(5, 0, 15), consistent with the conjecture.

## What it says about order 26

Under the conjecture, a hub with k legs and a bare path needs n >= k^2 - k + 6 vertices: 26 for k = 5 (exactly the S(5, 0, 15) above), 36 for k = 6. So a path is a poor balancer. The few order-26 trees with six or seven legs that are alpha all have a branchy rest, typically a second vertex with its own short legs or leaves.

That gives a concrete reading of the 194 unresolved trees. They are length-2 spiders whose rest is too small to be a path that rescues alpha, so most are probably non-alpha with deficit 2. They are hard for exact search because proving deficit >= 2 means exhausting every deficit-1 labeling, and the pure spiders already sit at deficit 2 from k = 6.

So, to "if it's our shape we account for it": the unresolved trees are not the two-hub family. They are a one-hub family with its own clean obstruction (the claim above) and a measurable rescue threshold.

## SAT settles all 194

analysis/alpha_sat.py encodes alpha existence for CaDiCaL (python-sat). It fixes the class of vertex 0 as the lower one, which complement symmetry allows. One variable per vertex and label, one per edge and value, tied both ways, every value on exactly one edge, and the roots of isomorphic sibling subtrees in increasing label order. Every SAT labeling is checked before it is printed.

Validation against Brinkmann's exact outcomes from t453.out: 40 of 40 alpha trees SAT, 40 of 40 deficit-1 trees UNSAT, 5 of 5 deficit-2 trees UNSAT.

On the 194 unresolved trees (600 s cap, 30 workers, about 7 minutes wall):

| Result | Trees | Mean s | Max s |
|---|---:|---:|---:|
| SAT (alpha, labeling checked) | 32 | 2.2 | 9.2 |
| UNSAT (no alpha) | 162 | 14.8 | 158.0 |

By legs at the top hub, the alpha ones are 3 of 14 at k = 4, 5 of 39 at k = 5, 16 of 62 at k = 6, 8 of 51 at k = 7 and none of 18 at k = 8 or 9. Trees Brinkmann could not decide in 300 s fall to SAT in 15 s on average, because clause learning reuses the forced-extreme reasoning the claim above uses, instead of rediscovering it in each branch.

The UNSAT results are proofs only as far as the encoding is right. No DRAT proof was logged. The 45 known non-alpha cases agreeing is the check so far.

With this the 1,500-tree sample is fully decided: 1,140 non-alpha (76.0%) and 360 alpha (24.0%). Scaled to the 75,991 trees it came from, about 57,750 order-26 trees have no alpha-labeling (about 1 in 4,850) and about 14,400 of the 72,151 still open are alpha-trees the heuristic missed.

## Not done

- No proof for spiders with a general rest, only the leaves-only claim and the path-tail table.
- Literature: done in notes/literature.md. The comet deficit is known. The leaves claim and the tail threshold were not found.

## Files

- analysis/spider_family.py: exact deficit table for S(k, l, t).
- analysis/alpha_sat.py: SAT decision of alpha existence (needs python-sat; the venv is ~/graceful25/alpha/spider/.venv).
- ~/graceful25/alpha/full26/t194.sat: SAT outcome, seconds, labels, tree for the 194.
- analysis/spider_shape.py: branch shapes at the top hub for an exact-run output.
- ~/graceful25/alpha/spider/family.csv: the exact table (k, l, t, n, deficit, seconds).
- ~/graceful25/alpha/spider/tails_alpha_edge.txt: alpha_edge rows for S(k, l, t) up to order 31.
