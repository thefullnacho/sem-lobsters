"""Summarize recorded odd search nodes by SEM stage and retry membership."""
import numpy as np

keys, odd, sem = np.memmap("matched.bin", dtype=np.uint64, mode="r").reshape(-1,3).T
retry = np.fromfile("retry.bin", dtype=np.uint64).reshape(-1,2)
idx = np.searchsorted(keys, retry[:,0])
assert len(np.unique(idx)) == len(retry) == 23458
assert np.array_equal(keys[idx], retry[:,0])
assert np.array_equal(sem[idx], retry[:,1])
stage = (sem >> 56).astype(np.uint8)
print("stage sizes", np.bincount(stage), "retry stages", np.bincount(stage[idx]))
print("group size median p90 p99 max >=100k >=1M total")
def report(name, x):
    if len(x):
        print(name, len(x), *np.percentile(x, [50,90,99]), x.max(),
              (x>=100000).sum(), (x>=1000000).sum(), x.sum(), flush=True)
report("all",odd)
report("retry",odd[idx])
for s in np.unique(stage):
    report("unstaged" if s == 0 else f"s{int(s)-1}", odd[stage==s])
print("largest retry costs (SEM, odd)")
for j in np.argsort(retry[:,1])[-5:][::-1]:
    print(retry[j,1],odd[idx[j]])
