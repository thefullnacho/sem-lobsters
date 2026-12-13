"""Run fresh paired SEM trials on the four most expensive retries.
Arguments: original sem_direct.c and c104.cert.gz. Requires networkx.
"""
import gzip, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from networkx import Graph
from networkx.algorithms.isomorphism import tree_isomorphism

def parse(row):
    _, edges, lab, *_ = row.split(";")
    graph = Graph()
    graph.add_edges_from(tuple(map(int, e.split("-"))) for e in edges.split(","))
    return graph, list(map(int, lab.split(",")))

def valid(g, f):
    sums = sorted(f[i]+f[j] for i,j in g.edges)
    return sorted(f)==list(range(1,26)) and sums==list(range(sums[0],sums[0]+24))

data = Path(__file__).resolve().parents[1]/"data/retry_labelled_n25.txt"
top = sorted(data.read_text().splitlines(),key=lambda r:-int(r.split(";")[3]))[:4]
with gzip.open(sys.argv[2],"rt") as stream:
    odd = [l for i,l in enumerate(stream) if i in {115948,137454,140271,625751}]
pairs = []
for row in top:
    g, f = parse(row)
    assert valid(g,f)
    matches = []
    for l in odd:
        h,z = parse(l)
        mapping = dict(tree_isomorphism(h,g))
        if mapping:
            assert sorted(abs(z[i]-z[j]) for i,j in h.edges)==list(range(1,48,2))
            assert len(set(z))==25 and min(z)==0 and max(z)==47
            a,b = mapping[z.index(0)], mapping[z.index(47)]
            matches.append((a,b))
    (edge,) = matches
    print("anchor",edge,"original edge sum",sum(f[i] for i in edge),flush=True)
    pairs.append((g,";".join(row.split(";")[:2])+"\n",edge))

# Keep the baseline RNG draw, overriding the root only for the anchor arm.
source = Path(sys.argv[1]).read_text()
marker = "order[k++] = root;"
assert source.count(marker)==1
source = source.replace(marker, """if (argc==6) {
        int a=atoi(argv[4]), b=atoi(argv[5]);
        root=(att%2)?b:a;
        int other=(att%2)?a:b;
        for(int j=0;j<deg[root];j++) if(adj[root][j]==other){
          adj[root][j]=adj[root][0]; adj[root][0]=other; break;
        }
      }
      """+marker)
def trial(job):
    index,mode,seed=job
    graph,line,edge=pairs[index]
    args=[str(binary),"2000","1000",str(seed)]
    if mode=="anchor":
        args.extend(map(str,edge))
    start=time.perf_counter()
    out=subprocess.check_output(args,input=line,text=True).strip()
    elapsed=time.perf_counter()-start
    solved=bool(out.split(";")[2])
    if solved:
        assert valid(graph,parse(out)[1])
    print(index+1,mode,seed,int(solved),out.split(";")[3].split()[-1],round(elapsed,3),flush=True)

with tempfile.TemporaryDirectory() as folder:
    binary=Path(folder)/"sem"
    subprocess.run(["gcc","-O3","-x","c","-","-o",binary],input=source,text=True,check=True)
    jobs=[(i,m,s) for s in range(1,11) for i in range(4) for m in ("baseline","anchor")]
    with ThreadPoolExecutor(12) as pool:
        list(pool.map(trial,jobs))
