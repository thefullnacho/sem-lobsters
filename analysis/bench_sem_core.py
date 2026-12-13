"""Run the bounded solver without providing old labels. Check each output independently."""
from pathlib import Path
import statistics
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[1]
order = int(sys.argv[2]) if len(sys.argv)>2 else 25
count = {23:301, 24:1012, 25:23458}[order]
lines = (root / f"data/retry_labelled_n{order}.txt").read_text().splitlines()
trees = [";".join(line.split(";")[:2]) for line in lines]
edges = [[tuple(map(int,e.split("-"))) for e in t.split(";")[1].split(",")] for t in trees]
top = sorted(range(len(lines)), key=lambda i:-int(lines[i].split(";")[3]))[:4]
if len(set(trees)) != count or len(trees)!=count:
    raise ValueError("Unexpected input corpus")
print("seed solved top4_solved median_draws max_draws total_draws leaf_calls seconds")
for seed in range(1,11):
    start = time.perf_counter()
    output = subprocess.check_output([sys.argv[1],str(seed),"250000"],
                                      input="\n".join(trees)+"\n",text=True)
    elapsed = time.perf_counter()-start
    success = set()
    draws = []
    calls = 0
    for i,(original,result) in enumerate(zip(trees,output.splitlines(),strict=True)):
        n,graph,labels,tries,visits,_ = result.split(";")
        if n+";"+graph != original:
            raise ValueError(f"Changed tree at {i}")
        draws.append(int(tries))
        calls += int(visits)
        if not labels:
            if int(tries)!=250000:
                raise ValueError("premature stop")
            continue
        f = list(map(int,labels.split(",")))
        if sorted(f)!=list(range(1,order+1)):
            raise ValueError(f"Bad permutation seed={seed} row={i}")
        s = sorted(f[u]+f[v] for u,v in edges[i])
        if s!=list(range(s[0],s[0]+order-1)):
            raise ValueError(f"Bad sums seed={seed} row={i}: {s}")
        success.add(i)
    print(seed,len(success),len(success.intersection(top)),statistics.median(draws),
          max(draws),sum(draws),calls,round(elapsed,3),flush=True)
