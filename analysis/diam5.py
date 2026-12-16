"""Every diameter-5 tree on 7-26 vertices as a pair of sides, with its alpha status.

A diameter-5 tree has a central edge c1-c2. Each side is the sorted tuple of leaf counts of
the centre's other neighbours (0 = a pendant leaf at the centre); at least one entry per side
is positive. Non-alpha status comes from ~/graceful25/history.t4xfXA/N.input. That file is the
complete non-alpha list at orders 7-21, 25 and 26. At 22-24 it is only the candidate set left
after the solver stages (notes/geometry/history/README.md), so there every diameter-5 candidate
was decided by alpha_sat_fast.py --no-prefilter (~/graceful25/diam5/fix2224/candN.sat), and the
SAT ones are dropped. Writes a pickle {n: (all shapes, non-alpha shapes)}.

Usage: python3 -B analysis/diam5.py OUT.pkl
"""
import sys, pickle
from branch_effort import parse
def ecc(g,s):
    d=[-1]*len(g); d[s]=0; q=[s]
    for x in q:
        for y in g[x]:
            if d[y]<0: d[y]=d[x]+1; q.append(y)
    return d
def desc(g):
    d=ecc(g,0); a=d.index(max(d)); da=ecc(g,a)
    if max(da)!=5: return None
    b=da.index(5); db=ecc(g,b)
    c1=next(v for v in range(len(g)) if da[v]==2 and db[v]==3)
    c2=next(v for v in range(len(g)) if da[v]==3 and db[v]==2)
    A=tuple(sorted((len(g[u])-1 for u in g[c1] if u!=c2),reverse=True))
    B=tuple(sorted((len(g[u])-1 for u in g[c2] if u!=c1),reverse=True))
    return tuple(sorted((A,B)))
# enumerate all diameter-5 descriptors for order n
def parts(S, mx):  # partitions of S as descending tuples, parts>=1
    if S==0: yield (); return
    for x in range(min(S,mx),0,-1):
        for r in parts(S-x,x): yield (x,)+r
def sides(budget):
    # side: r neighbours, leaf counts with at least one >0; vertices used = r + sum
    for used in range(2, budget+1):
        for k in range(1, used):        # k nontrivial neighbours
            for S in range(k, used-k+1):
                z = used - k - S          # pendant leaves at the centre
                if z < 0: continue
                for p in parts(S, S):
                    if len(p)==k: yield used, p+(0,)*z
res={}
for n in range(7,27):
    non=set()
    alpha=set()
    if 22<=n<=24:
        for line in open(f'/home/alex/graceful25/diam5/fix2224/cand{n}.sat'):
            out,_,_,tree=line.strip().split(';',3)
            assert out in ('SAT','UNSAT'), line
            if out=='SAT': alpha.add(tree)
    for line in open(f'/home/alex/graceful25/history.t4xfXA/{n}.input'):
        if line.strip() in alpha: continue
        t=desc(parse(line))
        if t: non.add(t)
    allD=set()
    side=list(sides(n-2))
    for u1,A in side:
        for u2,B in side:
            if u1+u2==n-2: allD.add(tuple(sorted((A,B))))
    assert non<=allD
    res[n]=(allD,non)
    print(n,len(allD),len(non),flush=True)
pickle.dump(res,open(sys.argv[1],'wb'))


def pendant_path_rule(F, z):
    """Side [1|0] (c1 carries only a pendant 2-path) opposite forks F, z leaves:
    conjectured non-alpha iff >= 3 forks or >= 2 forks with >= 2 leaves."""
    return len(F) >= 3 or sum(b >= 2 for b in F) >= 2
