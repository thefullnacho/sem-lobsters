# When two distances disagree

The proposed ordering by α-deficit fails at order 18 and fails again at 19 and 20. Compare pairs at the same order with different α-deficits. A reversal means that the tree missing fewer edge differences under global separation requires more inversions when all differences are present.

| Order | Non-α trees | Higher deficit, higher minimum I | Tied I | Reversed |
|---|---:|---:|---:|---:|
| 17 | 744 | 10,185 | 35 | 0 |
| 18 | 1,251 | 29,371 | 58 | 19 |
| 19 | 2,080 | 81,230 | 341 | 68 |
| 20 | 3,374 | 210,905 | 933 | 126 |

[Earlier results and first pair](../deficit.md). Pairs reuse trees, and counts of reversals need not grow as a fraction of pairs. At 20 just four deficit-1 trees account for all 126 reversals. Three at I=4 beat 26 deficit-2 trees at I=3. One at I=5 beats those 26 and another 22 at I=4.

| Order 20 deficit | I=1 | 2 | 3 | 4 | 5 | 6 | 7 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3049 | 224 | 33 | 3 | 1 | 0 | 0 | 0 |
| 2 | 0 | 0 | 26 | 22 | 8 | 5 | 1 | 0 |
| 3 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |

## Why the first reversal jumps straight to five

Consider a center with k ordinary two-edge legs and one extra neighbor bearing k+1 leaves, for k ≥ 2. Complement labels if needed to put the center in the low class. Write x for its label and y for the label of that extra neighbor. For every gracious labeling,

    6I = k [2(y−x) − 3(k+1)].

Indeed, in the [diameter-four identity](../README.md), m=3k+2, h=k+1, M=(k+1)(5k+4)/2 and Z=ky. Substitution gives the formula.

Zero is impossible. If I=0 then y−x=3(k+1)/2 and every high label is at least 2k+2, so x≥(k+1)/2 and hence x≥2. The x largest differences must use distinct leaves labeled 0 through x−1, because the center is the only low nonleaf. Adding the differences shows that all their high endpoints must have label m. Only the extra neighbor can serve two or more such leaves, so y=m and x≤k+1. But then x=(3k+1)/2 exceeds k+1.

Consequently I is a positive multiple of k/gcd(k,6). At k=5, the identity reads 3I=5(y−x−9). One checked witness has x=1 and y=13, so I=5 is attained. This explains why the order-18 tree with deficit one cannot have one, two, three or four inversions. The [independent enumerator](../../../analysis/deficit_examples.py) confirms both optima and the contrasting tree with deficit two and I=3. No novelty claim.

## The new diameter-five theorem

Restrict to the [pendant three-edge path family](../../diameter5.md) in commit 69b8ef9. At orders 17, 18, 19 and 20 the archived non-α sets contain 78, 110, 149 and 202 members respectively. Each matches the theorem's negative criterion. No reversal has **both** trees in this family at these orders. At 20 there are 197 family members with deficit one (184, 12 and 1 at I=1,2,3) and five with deficit two (2, 2 and 1 at I=3,4,6). This is a finite observation about ordering within a family. The theorem itself decides only whether α exists.

## Reproduction

[Raw deficit outcomes](20.raw) are center key and deficit. Brinkmann's solver finished 3,372 trees under a 30-second wall cap per tree. The two −1 entries are timeouts, keys 934584883608 and 989560465000. After subtracting all solved cases by maximum degree from [Brinkmann et al., p. 172](https://dmtcs.episciences.org/569/pdf), only one deficit-3 case each at degrees 10 and 9 remains. This inference assumes the published table and complete distinct archive. Neither case participates in a reversal. A later direct run of the same solver with a 2-hour cap returned deficit 3 for both (193 s and 121 s), so the inference is confirmed without the table.

[Checked witnesses](20.pairs) give center key, deficit, minimum I, then labels in preorder. The checker validates every witness and recomputes pair counts. Minimality relies on the exhaustive search. To reproduce from the repository root with the archived inputs, run the following. To use saved raw outcomes instead of redoing Brinkmann's searches, replace the higher_deficit.py command with a copy of 20.raw to the work directory.

```sh
work=$(mktemp -d)
archive=$HOME/graceful25/history.t4xfXA
gcc -O3 analysis/multi_alphadeficit.c -o "$work/brink"
g++ -O3 -std=c++17 -fopenmp analysis/inversion_masks.cpp -o "$work/masks"
python3 -B analysis/higher_deficit.py "$work" "$archive" 20
python3 -B analysis/twenty.py "$work" "$archive"
OMP_NUM_THREADS=5 "$work/masks" < "$work/20.def" | sort -n > "$work/20.pairs"
cmp "$work/20.pairs" notes/inversions/order20/20.pairs
python3 -B analysis/higher_check.py "$work" "$archive" 20
python3 -B analysis/twenty.py "$work"
```

An alternate difference order (change the scheduling test from n−1−big ≤ small to n−1−big < small) agreed on all 101 trees with I ≥ 3, including every reversal participant. A further largest-first run was stopped partway for cost. Its completed cases also agreed.
