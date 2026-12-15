# Rosa 1967 and Huang–Kotzig–Rosa 1982 through secondary sources

The originals have no legal free copy online. They can be had by interlibrary loan:
- **Rosa 1967.** *Theory of Graphs*, International Symposium, Rome 1966 (OCLC 430155), pp. 349–355.
- **Huang, Kotzig, Rosa 1982.** "Further results on tree labellings", *Utilitas Mathematica* 21C (1982), pp. 31–48.

utilitasmathematica.com is not the publisher; Combinatorial Press flags it as fraudulent.

Until the scans arrive, these five secondary sources were read (local copies are not in the repo):
- **Edwards and Howard**, *A Survey of Graceful Trees*. Has the most Huang–Kotzig–Rosa (HKR) detail.
- **Van Bussel**, PhD thesis, Toronto 2000. Has HKR's two non-α theorems and a count table.
- **Cavalier**, thesis, USC 2009. Has Rosa's results with proofs and restates HKR.
- **Gallian**, *A Dynamic Survey of Graph Labeling*, 2026 edition.
- **Krishnaa 2004**, which only cites the two papers.

## What HKR 1982 proved about α-labelings (as restated)

1. **Diameter 4.** A diameter-4 tree that is not a caterpillar has no α-labeling.
   - Sources: Edwards–Howard Prop. 2; Van Bussel Thm 1.16; Cavalier Thm 3.10.
   - The proof first shows that a diameter-4 caterpillar has no α-labeling with label 0 on its centre.
   - **Correction to this repo.** It previously credited Stefanec 2009, which is a later restatement. All notes and code now credit HKR 1982.
   - **Unresolved.** Shiue–Lu and Superdock attribute the theorem to Rosa 1967 (see the adversarial review). The originals will settle this.
2. **Three-leaf spiders.** S(p,q,r) is α iff (p,q,r) ≠ (2,2,2).
   - Four-leaf spiders S(p,q,r,s) are α when at least two legs differ from 2.
3. **P_rs.** This is the diameter-3 tree T_rs with every edge subdivided. It is α iff |r−s| ≤ 1.
4. **Subdivision theorem.** Let T have n ≡ 0 (mod 4) vertices, all of odd degree. Then T with every edge subdivided has no α-labeling.
   - Sources: Edwards–Howard Thm 15; Van Bussel Thm 1.17.

## Theorem 4 is a case of the parity lemma

The subdivided tree has:
- 2n − 1 vertices and m = 2n − 2 edges;
- odd-degree vertices that are exactly the original n vertices, which form one colour class.

With n ≡ 0 (mod 4):
- m(m+1)/2 = (n−1)(2n−1) is odd;
- 0 + … + (n−1) = n(n−1)/2 is even;
- (n−1) + … + (2n−2) = 3n(n−1)/2 is even.

Neither class sum has the parity of m(m+1)/2, so Brinkmann et al. 2012, Cor. 4.2 (`analysis/parity_block.py`) applies. A machine check agrees: all 91 such subdivided trees from n = 4, 8, 12, 16 are parity-blocked. Brinkmann et al. may say this themselves, so no novelty is claimed.

## Bearing on the pendant-path theorem

None of the restated results implies or contradicts the rule in [diameter5.md](diameter5.md). The only overlaps are the spiders with three or four leaves inside the family; the adversarial review already checked those, and they agree.

Edwards–Howard and Van Bussel also list:
- the HKR results on graceful (not α) labelings;
- Theorem 16, Kotzig's path-extension results, which are about gracefulness.

## An independent check on the archive

Van Bussel's Table 3.2 counts the non-α trees by order n and diameter d, for n ≤ 18. It was computed independently in 2000. The archived non-α lists (`~/graceful25/history.t4xfXA/N.input`) match it in every cell for n = 7..18.

| n | d=4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16 | 119 | 141 | 140 | 18 | 12 | 2 | |
| 17 | 166 | 222 | 268 | 45 | 39 | 2 | 2 |
| 18 | 224 | 353 | 473 | 108 | 82 | 6 | 5 |

The adversarial review had noted that the archive was not independent of this project. Through order 18 it now has an outside check.

## What is still open

- Read the originals, which would settle:
  - the 1967 vs 1982 attribution;
  - whether HKR or Rosa treat diameter 5 at all.
- Bermond–Sotteau 1976 has not been seen.
- The lobster conjecture is Bermond's (1979); none of these sources credits HKR with lobster results.
