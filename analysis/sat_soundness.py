"""Soundness check for alpha_sat_fast.py: decide every tree of orders LO..HI with each variant
and compare with the archived non-alpha lists. usage: sat_soundness.py LO HI"""
import sys, itertools, time
sys.path.insert(0, '/home/alex/sem-lobsters/analysis')
from multiprocessing import Pool
import alpha_sat_fast as F

def canon(adj):
    n = len(adj)
    def bfs(s):
        d=[-1]*n; d[s]=0; q=[s]
        for x in q:
            for y in adj[x]:
                if d[y]<0: d[y]=d[x]+1; q.append(y)
        return d
    d=bfs(0); a=d.index(max(d)); da=bfs(a); b=da.index(max(da)); db=bfs(b); D=max(da)
    centers=[v for v in range(n) if max(da[v],db[v])==(D+1)//2]
    def code(v,p): return '('+''.join(sorted(code(w,v) for w in adj[v] if w!=p))+')'
    return min(code(c,-1) for c in centers)

def trees(n):
    level={canon([[1],[0]]):[[1],[0]]}
    for k in range(3,n+1):
        nxt={}
        for g in level.values():
            for v in range(k-1):
                h=[list(a) for a in g]+[[v]]; h[v].append(k-1)
                c=canon(h)
                if c not in nxt: nxt[c]=h
        level=nxt
    return level

def line(g):
    n=len(g); return f"{n};"+",".join(f"{u}-{v}" for u in range(n) for v in g[u] if u<v)

def run(args):
    l, opts = args
    F.OPTS.update(opts)
    return F.solve(l).split(';')[:3]

if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    variants={'all':{}, 'base':{'prefilter':False,'mirror':False,'sum':False},
              'mirror':{'prefilter':False,'sum':False}, 'sum':{'prefilter':False,'mirror':False}}
    with Pool(2) as pool:
        for n in range(lo,hi+1):
            T=trees(n)
            arch=set()
            for s in open(f'/home/alex/graceful25/history.t4xfXA/{n}.input'):
                n2,e=s.strip().split(';')[-2:]
                g=[[] for _ in range(int(n2))]
                for x in e.split(','):
                    a,b=map(int,x.split('-')); g[a].append(b); g[b].append(a)
                arch.add(canon(g))
            assert arch<=set(T), n
            keys=list(T); lines=[line(T[k]) for k in keys]
            out={}
            for name,o in variants.items():
                t=time.time()
                res=pool.map(run,[(l,{**{'prefilter':True,'mirror':True,'sum':True},**o}) for l in lines],chunksize=50)
                bad=sum((r[0]=='UNSAT')!=(k in arch) for r,k in zip(res,keys))
                reasons={}
                for r in res:
                    if r[0]=='UNSAT': reasons[r[2]]=reasons.get(r[2],0)+1
                print(n,len(T),len(arch),name,'disagree',bad,reasons,f'{time.time()-t:.1f}s',flush=True)
