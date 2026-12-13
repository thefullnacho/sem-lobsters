# Comparing searches on the same trees

On 2026-12-13 the received archive passed its SHA-256 manifest. The uncompressed orders 13 through 24 matched the original run hashes, and all 105 compressed order-25 chunks matched the December 11 final manifest.

The independent checker accepted 167,878,159 odd-graceful records across orders 13 through 25. Each order had distinct tree codes and matched the local A000055 count. At order 25 it also accepted 104,636,890 SEM records. The sorted lists of tree codes agreed exactly. This checks coverage by count and distinctness without independently generating all trees.

The checker tests connectivity with n−1 edges, label ranges, uniqueness and the full set of differences or consecutive sums. A tree code opens each vertex with a 1, concatenates sorted child codes and closes with a 0. This can be decoded without ambiguity. Rooting at the centre and taking the smaller code for two centres removes dependence on vertex numbering. At order 25 the code occupies 50 bits.

## Recorded odd-graceful search nodes at order 25

| SEM group | Trees | Median | 90th percentile | Exactly 24 | At least 100,000 | At least 1,000,000 |
|---|---:|---:|---:|---:|---:|---:|
| All | 104,636,890 | 26 | 1,026 | 44,494,792 | 994,526 | 311 |
| Retry | 23,458 | 137.5 | 6,030 | 9,820 | 92 | 11 |

The four largest SEM retry counts were 14,003,802,336, 12,039,514,055, 11,006,408,963 and 10,928,875,236. All four trees had 24 odd-graceful nodes, the observed minimum. The fifth had 5,029.

The retry group has a higher median but the ranking changes substantially. The 11 overlaps at one million nodes are a threshold count across the full dataset, unrelated as a selection rule to the 11 final c104 retry examples. The fourth field records the successful solver's node counter. It can omit earlier failed stages. Search order, restarts and different work per node limit comparisons. These results describe these implementations and do not establish intrinsic difficulty or a speedup.

## Reproduce

Use a fresh scratch directory with verified gzip files in verified/ (flatten the n25 directory). Set REPO to the repository and SEM to the order-25 SEM .txt.xz file. Requires Bash, GNU tools, GCC with OpenMP, Python and NumPy.

```bash
set -eo pipefail
mkdir codes scodes sem
g++ -O3 -std=c++17 "$REPO/analysis/tree_cert.cpp" -o tree_cert
g++ -O3 -std=c++17 -fopenmp "$REPO/analysis/join_cert.cpp" -o join_cert
./tree_cert 25 sem < "$REPO/data/retry_labelled_n25.txt" > retry.bin
for f in verified/*.gz; do
  b=${f##*/}
  n=25
  if [[ $b == cert_n* ]]; then n=${b:6:2}; fi
  gzip -dc "$f" | ./tree_cert "$n" odd > "codes/$b.bin"
done
xz -dc "$SEM" | split -l 1000000 -d -a3 - sem/s
for f in sem/s*; do
  ./tree_cert 25 sem < "$f" > "scodes/${f##*/}.bin"
done
./join_cert
python3 "$REPO/analysis/compare_costs.py"
```
