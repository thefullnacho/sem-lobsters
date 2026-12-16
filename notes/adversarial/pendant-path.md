# Adversarial review: the diameter-5 pendant-path rule

Claim under review (proved in commit 69b8ef9, `notes/diameter5.md`, "Theorem: the
pendant-path rule"). T has a vertex c whose neighbours are z >= 0 leaves, s >= 1
forks u_j (each with b_j >= 1 leaf children and nothing else), and one pendant path
c-p-q-r. **T is alpha iff s = 1, or s = 2 and some b_j = 1.** z does not matter.

Reviewer setup: an independent session, given the statement only.
- The literature search (step 1) ran in a background agent while the step-2
  decider was being written. Its findings were written into this note before any
  step-2 results were.
- The proof (step 3) was not opened until every step-2 run had been designed and
  launched.

## Verdict

**Survived.** Not refuted, and not found in the literature.

The strongest case **against** the claim, stated first:
- **Exhaustive confirmation stops at order 21.**
  - At order 22, 16 claimed-non-alpha shapes are undecided: a 2·10^9-node search
    found no labeling, but did not finish.
  - At orders 25-34, 63 of 90 random claimed-non-alpha cases were undecided; 27
    were decided, all in agreement.
  - Beyond order 21 the "non-alpha" half of the claim therefore rests on the proof
    alone, plus the archive, which is not independent.
- **The proof's Step 3 (ii) is asserted, not written** ("a tight counting
  argument"). I supplied the missing argument and it holds, but the written proof
  has a gap there (issue 1 below).
- **All exact search here uses one design** (difference-descending backtracking).
  No structurally different decider, such as SAT, was run.
- **The theorem's "4,484 shapes to order 26" check** uses the same archive as this
  review's secondary cross-check.

In favour:
- **Exhaustive search, orders 6-21.** The independent decider agrees with the
  claim on all 1,194 family shapes. It was validated on all 13,187 trees up to
  order 15, and every positive certificate was re-checked in Python.
- **Re-derivation by hand.** Every step of the proof checks out, including the
  complement and mirror reductions and the block and sum identities.
- **Intermediate claims enumerated.** Every alpha labeling of every family tree up
  to order 13 has the structure the proof says is forced, with 0 violations out of
  more than 470,000 labelings.
- **The s=2 construction** holds for b, z ≤ 150.
- **No source found** that states or contradicts the claim. The nearest is
  Shiue-Lu 2012, Thm 2.3, which requires a central vertex, and these trees have a
  central edge.

## 1. Literature

**Result: these searches found no prior statement of the rule. They found nothing
that implies it in full, and nothing that contradicts it.** That is a statement
about these searches only, not a novelty claim. A delegated search agent ran the
searches; its report is summarised below. Items marked "secondary" were seen only
as restated by another source.

### Results that contain special cases of the claim (all consistent with it)

- **Huang, Kotzig, Rosa**, "Further results on tree labellings", *Utilitas Math.*
  21c (1982) 31-48. Seen only as restated in R. Štefanec, "σ-valuation of trees",
  ŠVOČ 2009, Comenius Univ., Thms 1.4-1.5 (secondary):
  - the spider S(p,q,r) is alpha iff (p,q,r) ≠ (2,2,2);
  - the spider S(p,q,r,s) is alpha if at least two legs are not 2.

  These spiders sit inside the family as follows:
  - s=1, b=(1), z=1 is S(1,2,3): alpha.
  - s=2, b=(1,1), z=0 is S(2,2,3): alpha.
  - s=2, b=(1,1), z=1 is S(1,2,2,3): alpha.

  All three agree with the claim. The first claimed-negative spider,
  S(2,2,2,3) (s=3, z=0), is not covered by the HKR condition.

### Results that contradict the claim

None found.

### Related partial results

- **Diameter 4** (the validation rule used in section 2).
  - A diameter-4 tree that is not a caterpillar has no alpha-labeling. Shiue-Lu
    (below, Cor 2.1) and Superdock (arXiv:1403.1564, Thm 2.77) both attribute
    this to A. Rosa, "On certain valuations of the vertices of a graph", *Theory
    of Graphs* (Rome 1966), Gordon & Breach/Dunod 1967, 349-355. The Rosa original
    was not seen.
  - Caterpillars are alpha (Rosa 1967).
- **C.-L. Shiue, H.-C. Lu**, "Trees which admit no α-labelings", *Ars Combin.* 103
  (2012) 453-463.
  - **Thm 2.3.** Suppose the centre of T is a vertex c, every component of T−c is
    a star or a single vertex, and any two components T_i, T_j have
    |E(T_i)|+|E(T_j)| < |V|−1. Then T is not alpha.
  - **Cor 2.2.** The spider with k legs of length 3 is alpha iff k ≤ 4.
  - **Why it does not settle the claim.** T−c does split into stars here (the
    forks, the leaves, and p-q-r). But a diameter-5 tree has an edge as its
    centre, so the hypothesis fails. The hypothesis really is needed: dropping it
    would make P6 (s=1, b=(1), z=0) non-alpha, and P6 is alpha. A diameter-5
    analogue of Thm 2.3 is the natural home for this rule, and none was found.
- **G. Brinkmann, S. Crevals, H. Mélot, L. Rylands, E. Steffen**, "α-labelings and
  the structure of trees with nonzero α-deficit", *DMTCS* 14:1 (2012) 159-174.
  - Computed α-deficits exhaustively for all trees up to 26 vertices. No list by
    diameter and no diameter-5 statement.
  - **Lemma 5.1.** Adding p pendant vertices at one vertex leaves the deficit
    unchanged once p ≥ (|V1|−1)(|V2|+1). That bears on "z is irrelevant", but
    only for large z.
- **Rosa, Širáň**, "Bipartite labelings of trees and the gracesize", *J. Graph
  Theory* 19 (1995) 201-205. Comet deficits; cited via Brinkmann et al. and
  Gallian (secondary).
- **T. Ahmed, H. Snevily**, "The α-labeling number of comets is 2", *Bull. ICA* 72
  (2014) 25-40 (secondary). Covers the all-forks diameter-4 case; the results are
  about the α-labeling number, not about alpha itself.
- **P. Hrnčiar, A. Haviar**, "All trees of diameter five are graceful", *Discrete
  Math.* 233 (2001) 133-150. Graceful only, not alpha.
- **H. Hua, E. Krop, C. Raridan**, arXiv:1412.6984 (2014), and **S. Ghosh**,
  arXiv:1306.2932 (*Ars Combin.* 136 (2018)). Diameter-5 lobsters with restricted
  alpha labelings; no characterisation.
- **J. A. Gallian**, "A Dynamic Survey of Graph Labeling", *Electron. J. Combin.*
  DS6, 29th ed. (Nov 2026). §3.1 and Table 3 were read. No diameter-4 or
  diameter-5 alpha characterisation. Its non-alpha tree examples are Rosa's
  subdivided K_{1,3} and Shiue-Lu's spiders.
- Kotzig (cited in Superdock, Thm 2.74): subdividing an edge arbitrarily yields
  only finitely many non-alpha trees. Not directly applicable.

### Searches run (all WebSearch, standard mode)

1. `alpha-labeling trees diameter 5 characterization`
2. `Gallian dynamic survey graph labeling alpha-labeling trees diameter 4 "Huang, Kotzig and Rosa"`
3. `Brinkmann Crevals Mélot Rylands Steffen alpha-labelings structure of trees nonzero alpha-deficit`
4. `Gallian "dynamic survey of graph labeling" 2024 OR 2025 ds6 pdf`
5. `Huang Kotzig Rosa "Further results on tree labellings" alpha-valuation diameter four not caterpillar` (no full text)
6. `"α-labeling" lobster "diameter five" OR "diameter 5" tree characterization alpha-valuation`
7. `Ghosh "On certain classes of graceful lobsters" arXiv 1306.2932 alpha-labeling diameter`
8. `Rosa 1967 "On certain valuations of the vertices of a graph" pdf alpha-valuation trees diameter 4` (no full text)
9. `non-alpha trees "pendant path" OR "forks" "α-labeling" tree necessary condition central vertex stars` (nothing relevant)
10. `Ahmed Snevily "α-labeling number of comets is 2" C'_{m,j}`
11. `banana trees firecrackers "α-labeling" OR "alpha labeling" trees diameter` (nothing relevant)

**Read in full:**
- Shiue-Lu (scan);
- Brinkmann et al.;
- Gallian §3.1 and §2.1, grepped for "diameter", "not have an α", "non-α" and "HKR";
- Superdock §2.14;
- Štefanec 2009;
- Hua-Krop-Raridan.

**Not seen:**
- the Rosa 1967 and HKR 1982 originals;
- Bermond-Sotteau 1976;
- Van Bussel's 2000 thesis;
- Amutha-Kathiresan;
- Wang-Jin-Lu-Zhang.

## 2. Independent brute force

### Code (`analysis/adversary/`, written from scratch; no repo analysis code read or imported)

- **`alphadec.c`** is an exact alpha decider.
  - WLOG the class of vertex 0 is low (complementation). Differences are placed in
    decreasing order: the largest unused d must be realised by an edge
    (x, x+d) with at least one endpoint unlabelled.
  - Branching covers every x and every choice of fresh vertex or fresh edge, so the
    search is exhaustive.
  - Symmetry breaking: skip a candidate if some ancestor-or-self (tree rooted at
    vertex 0) has a lower-indexed sibling whose rooted subtree is isomorphic, with
    both subtrees wholly unlabelled. Swapping them is an automorphism fixing every
    labelled vertex.
  - Prints a labeling, `0` (none exists), or `?` (node budget exhausted).
  - `alphadec_leaftwin.c` is the first version, which merges only twin leaves.
- **`family.py`** builds the family, runs the decider, and **re-verifies every
  positive certificate in Python** (labels a permutation of 0..m, differences
  {1..m}, a threshold exists).
- **`archive_xcheck.py`** compares against `~/graceful25/history.t4xfXA/N.input`
  (secondary evidence only).
- **`check_construction.py`** and **`forced_structure.py`** belong to section 3.

### Validation (before any family run)

`python3 family.py validate 15` runs over all 13,187 trees on 2-15 vertices
(networkx `nonisomorphic_trees`):
- every caterpillar is alpha;
- every diameter-4 non-caterpillar is non-alpha;
- no unknowns;
- the numbers of non-alpha trees at orders 7..15 are 1, 2, 5, 11, 22, 44, 82, 147,
  254. These equal the line counts of the archived non-alpha lists.

**A bug found by validation, and fixed.** The first version of the
subtree-isomorphism symmetry rule had a missing string terminator in the subtree
signature. Leaf signatures inherited stale bytes from the previous tree in a
batch, and the decider then wrongly rejected one caterpillar per order (7-14).
Validation flagged it as `cat_nonalpha=1`. After the fix (`sig[v][len] = 0`):
- validation passes through order 15;
- the family results through order 18 are identical to the leaf-twin-only
  version's (which had passed validation through order 14).

### Family results (exhaustive, all (z, b_1 ≤ … ≤ b_s) with the given order)

| order | shapes | alpha | non-alpha | undecided | disagreements |
|---|---|---|---|---|---|
| 6 | 1 | 1 | 0 | 0 | 0 |
| 7 | 2 | 2 | 0 | 0 | 0 |
| 8 | 4 | 4 | 0 | 0 | 0 |
| 9 | 6 | 6 | 0 | 0 | 0 |
| 10 | 10 | 8 | 2 | 0 | 0 |
| 11 | 14 | 10 | 4 | 0 | 0 |
| 12 | 21 | 12 | 9 | 0 | 0 |
| 13 | 29 | 14 | 15 | 0 | 0 |
| 14 | 41 | 16 | 25 | 0 | 0 |
| 15 | 55 | 18 | 37 | 0 | 0 |
| 16 | 76 | 20 | 56 | 0 | 0 |
| 17 | 100 | 22 | 78 | 0 | 0 |
| 18 | 134 | 24 | 110 | 0 | 0 |
| 19 | 175 | 26 | 149 | 0 | 0 |
| 20 | 230 | 28 | 202 | 0 | 0 |
| 21 | 296 | 30 | 266 | 0 | 0 |
| 22 | 384 | 32 | 336 | 16 | 0 decided disagree |

**Orders 6-21 are exhaustive and agree with the claim on all 1,194 shapes.**

**Order 22.** 368 of 384 shapes were decided, all in agreement. 16 claimed-non-alpha
shapes hit the 2·10^9-node budget without a labeling being found, so they are
**undecided**, not confirmed:
- z = 1: (1,2,2,3,4), (1,1,1,2,2,4), (1,1,1,2,3,3), (1,1,2,2,2,3)
- z = 2: (1,1,2,3,4), (1,2,2,3,3), (1,1,1,1,2,4), (1,1,1,2,2,3)
- z = 3: (1,1,2,2,4), (1,1,2,3,3), (1,2,2,2,3), (1,1,1,1,2,3), (1,1,1,2,2,2)
- z = 4: (1,1,2,2,3), (1,1,1,1,2,2)
- z = 5: (1,1,1,2,3)

These are mixed fork sizes with little symmetry for the search to exploit. Order 23
was started and then stopped, because it would mostly produce such unknowns.

The leaf-twin-only build independently gave the same results for orders 7-17, and
for 18 (and 19 except four budget-outs).

The alpha count at every order is 2(N−6), the number of claimed-alpha shapes: N−5
with s = 1 and N−7 with s = 2, b = (1, ·).

**Archive cross-check (secondary).** For every order 6..26, a family tree appears
in the archive's diameter-5 non-alpha list exactly when the claim says
non-alpha. That covers 4,485 family shapes with 0 disagreements. The archive is
not independent of the original author: the theorem's own "Checks" paragraph
cites the same 4,484 shapes on orders 7–26. It also has a suspicious total-count
plateau at orders 24→25 (36,556 → 36,903), though the diameter-5 subcounts grow
smoothly. So this cross-check adds little beyond order 22.

### Random larger trees (orders 25-34, extreme parameters)

`python3 family.py random 120 25 34 20261215 300000000`, with modes z=0, large z,
one huge fork, many 1-leaf forks, s=2, s=3, mixed, and a budget of 3·10^8 search
nodes per tree.

The command was rerun in parallel with the same seed (`random_cases` fixes the case
list). It produced 120 cases:
- 20 bigfork, 17 mixed, 8 ones, 21 s2, 18 s3, 18 z0, 18 zbig;
- 30 claimed alpha, 90 claimed non-alpha.

| outcome | count |
|---|---|
| claimed alpha, verified labeling found | 29 |
| claimed alpha, undecided at 3·10^8 | 1: z=9, forks (1,18), order 34 |
| claimed non-alpha, **exhaustively decided non-alpha** | 27 (orders 25-33) |
| claimed non-alpha, undecided (no labeling found) | 63 |
| disagreements | **0** |

**The one claimed-alpha undecided case.** It is a search-order weakness, not a
counterexample:
- the s=2 construction labels it (`check_construction.check(18, 9)` is True);
- rerunning with a 5·10^9 budget found a verified labeling in 124 s.

For the 63 undecided cases, the runs show only that the search found no
counterexample labeling within its budget. That is weak evidence.

## 3. Proof audit (`notes/diameter5.md`, "Theorem: the pendant-path rule")

The proof was read only after every brute-force run above had been designed and
launched.

**Method.**
- Re-derived each step by hand.
- Then tested the proof's *intermediate* claims, not just its conclusion, by
  machine. `forced_structure.py` enumerates **every** alpha labeling (no symmetry
  breaking, both class orientations) of every family tree on 6-13 vertices:
  8, 24, 80, 296, 1,392, 7,912, 52,896 and 407,472 labelings.
- Each labeling was normalised as in the proof (complement so X is low, then
  mirror if f(q) < f(c)). Every one satisfies the forced structure:
  - (A) every X label below a = f(c) is a fork leaf on the vertex labelled m;
  - (B) f(q) = x−1, and the vertex labelled x is p or r;
  - (C) the high side is {q}, or it is {leaf a+1, q} with x−1 = a+2.
- **0 violations.**

**Checked and correct.**
- **Bipartition.** X = {c, q} ∪ fork leaves, x = B+2.
- **Complement reduction** to X low.
- **Mirror.** X: u ↦ x−1−u, Y: y ↦ m+x−y maps Y onto x..m and sends d ↦ m+1−d.
  It keeps X low and exchanges the blocks S and G with a ↦ x−1−a. So "WLOG q
  high" is legitimate.
- **Step 1.** Block sizes: k = x−a−1, then a, then 1, for x = B+2 edges in total.
  The non-c edges number exactly 2+B. G-edges need u < a and S-edges need u > a.
  The extra edge on q's side cannot carry an S or G value, so it carries h.
- **Step 2 sum.** Σy = a·m, which forces every low leaf onto the vertex labelled m.
- **Step 3 identity.** Σ_small (y−x) = g−e. Verified: Σu = kx − k(k+1)/2 + g − e
  and Σd = k(k+1)/2.
- **Case analysis.**
  - (i) The N leaves below e need N distinct values from a set of exactly N.
  - (iii) M−1 middle leaves all need i ≥ 1, so q gets i = 0 plus one other value.
  - (iv) The induction gives i = M−j+1 and y = x+1, which leaves {0, 1} for q.
  - The conclusions e = a+1, g = x−1 and M = 1 follow.
- **Construction (s = 2).**
  - `check_construction.py 150 150` re-checks the stated labeling with an
    independent alpha checker, including a tree-shape check, for b = 1..150 and
    z = 0..150. That is 22,650 cases with 0 failures; the note claims b, z < 40.
  - The difference bookkeeping in the note ({1,2}, {3} ∪ {5..z+6}, {4},
    {z+7..m}) is right.
- **s = 1.** Deleting the leaves leaves the path fork-c-p-q, so T is a
  caterpillar, and caterpillars are alpha (Rosa 1967).

### Issues, ranked by severity (none invalidates the proof)

1. **(Moderate: a written gap, though the step is true.)** Step 3 (ii), "a tight
   counting argument", is asserted, not written. The missing argument:
   - the values 1..j can only be realised by edges whose X-end is ≥ x−j;
   - above g every label is a leaf with one edge;
   - so by induction leaf x−j takes difference j and ends at the vertex labelled x.

   It should be written out, since (iii) depends on it.
2. **(Minor.)** In the case "h-edge = q's edge", the proof uses W* without noting
   that a ≥ 1. That holds because k = 1 gives a = x−2 = B ≥ 1. Likewise the final
   paragraph uses W* when a may be 0 (k = 2, B = 1). Then there are no low leaves,
   the h-leaf is the only fork leaf, and s = 1. Both cases are harmless, but W* is
   undefined there.
3. **(Minor.)** Step 1's "the extra edge can only carry h" compresses two facts:
   - every G value is taken by the a low-side edges;
   - an S value needs a high X-end.

   Both are true.
4. **(Minor: wording.)** In Step 3 (iii), "Only M values have i ≥ 1, so q must
   take i = 0" should say: the M−1 leaves take M−1 of the M values with i ≥ 1, so
   q's two edges take i = 0 and the one remaining value.
5. **(Not audited.)** The side remark "These are exactly the diameter-5 trees with
   a [1|0] side" uses notation that is not defined in this section. It plays no
   part in the proof.
6. **(Process: on the Checks paragraph, not the proof.)**
   - "Matches all 4,484 shapes … on 7–26 vertices" relies on the same archive used
     in section 2's secondary cross-check, so it is not independent evidence. (The
     4,484 figure itself is right: my own family count for orders 7-26 is 4,484.)
   - The referee's search went to order 14 only. This review's exhaustive search
     extends independent coverage to the orders listed in section 2.

No unjustified "forced" step, missed case, symmetry misuse or off-by-one was found.

## 4. What could NOT be checked

- The Rosa 1967 and Huang-Kotzig-Rosa 1982 originals, Bermond-Sotteau 1976, Van
  Bussel's thesis, Amutha-Kathiresan and Wang-Jin-Lu-Zhang were not seen.
  "Not in the literature" means only "not found by the searches listed".
- Complete exhaustive coverage beyond order 21. At order 22, 16 shapes are
  undecided. At orders 25-34 only a random sample was run, and 63 of its 90
  claimed-non-alpha cases are undecided.
- A second, structurally different decider (for example SAT). No SAT solver was
  installed and none was added. The two search programs here (`alphadec.c` and the
  unsymmetrised enumerator in `forced_structure.py`) share the
  difference-descending design, so a design-level blind spot common to both cannot
  be excluded. The validation against diameter 4 and the archive counts argues
  against one.
- The archive's provenance and completeness, given the count plateau at orders
  24→25.
- The proof was audited by hand and by intermediate-claim enumeration to order 13.
  It was not formalised.

## Commands run

```
gcc -O2 -Wall -o analysis/adversary/alphadec analysis/adversary/alphadec.c
gcc -O2 -o analysis/adversary/alphadec_leaftwin analysis/adversary/alphadec_leaftwin.c
cd analysis/adversary
python3 family.py validate 15            # (and validate 14 with the leaf-twin build, before the rewrite)
python3 family.py family 17              # leaf-twin build: orders 7-17, 0 disagreements
python3 family.py family 18 0 6          # fixed build: orders 6-18
python3 family.py family 24   # orders 19-22 completed; stopped during 23 0 19
python3 archive_xcheck.py 26
python3 family.py random 120 25 34 20261215 300000000   # parallel rerun (first, sequential attempt stopped)
python3 check_construction.py 150 150
python3 forced_structure.py 13
# logs: analysis/adversary/logs/
```

## Addendum (2026-12-15, main session)

The archive cross-check in section 2 treated `~/graceful25/history.t4xfXA/N.input` as the complete non-α list at every order. At orders 22–24 it is only the set of candidates left after the solver stages; see notes/geometry/history/README.md. All 1,397 family trees among those candidates were then decided by `alpha_sat_fast.py --no-prefilter`, and every one is UNSAT. The cross-check's conclusion stands, and orders 23 and 24 are now confirmed by SAT as well (notes/diameter5.md).
