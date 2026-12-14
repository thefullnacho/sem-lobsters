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

For k = 2 the a = 1 case goes through, and these trees are alpha. Brinkmann's exact search agrees on every case run (k = 2..8, l = 0..5, and every tail row below). This is short and classical in flavour, so it is probably in the literature (Gallian's survey, spiders and subdivided stars). Check before claiming it.

Exact alpha-deficits with no tail (l = 0..5 all give the same value):

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| deficit | 0 | 1 | 1 | 1 | 2 | 2 | 2 |

## How much tail buys alpha back

Add one pendant path of length t at the hub, giving S(k, l, t). Exact deficit from analysis/spider_family.py (Brinkmann, 30 s cap, n <= 26, T = cap reached):

```
            t = 0 1 2 3 4 5 6 7 8 9 ...
k=2 l=0  0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
k=3 l=0  1 1 1 1 1 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0
k=4 l=0  1 1 1 1 1 1 1 1 1 0 1 0 1 0 0 0 0 0
k=5 l=0  1 1 2 1 1 1 1 1 1 1 1 1 1 T T 0
k=6 l=0  2 2 2 2 2 1 1 1 1 1 1 T T T
```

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

## Not done

- No proof for spiders with a general rest, only the leaves-only claim and the path-tail table.
- The 194 are still formally unresolved. A SAT or CP-SAT encoding of alpha existence may prove them non-alpha faster than Brinkmann's search; neither solver is installed here.
- Literature check for the claim and the threshold.

## Files

- analysis/spider_family.py: exact deficit table for S(k, l, t).
- analysis/spider_shape.py: branch shapes at the top hub for an exact-run output.
- ~/graceful25/alpha/spider/family.csv: the exact table (k, l, t, n, deficit, seconds).
- ~/graceful25/alpha/spider/tails_alpha_edge.txt: alpha_edge rows for S(k, l, t) up to order 31.
