"""Branch shapes at the top hub for trees in an exact-run output (o;secs;N;edges).

usage: python3 spider_shape.py RUN_OUT OUTCOME|all [x]
L = leaf, P2 = pendant 2-path, P3 = pendant 3-path, Y = cherry; other branches as nested parens.
"""
import sys,collections
def parse(spec,n):
    A=[[] for _ in range(n)]
    for e in spec.split(','):
        u,v=map(int,e.split('-'));A[u].append(v);A[v].append(u)
    return A
def canon(A,r,p):
    ch=sorted(canon(A,c,r) for c in A[r] if c!=p)
    return '('+''.join(ch)+')'
def name(s):
    return {'()':'L','(())':'P2','((()))':'P3','(()())':'Y'}.get(s,s)
cnt=collections.Counter()
for line in open(sys.argv[1]):
    o,t,n,spec=line.strip().split(';')
    if sys.argv[2]!='all' and o!=sys.argv[2]: continue
    n=int(n);A=parse(spec,n)
    h=max(range(n),key=lambda v:len(A[v]))
    br=collections.Counter(name(canon(A,c,h)) for c in A[h])
    d=sorted((len(a) for a in A),reverse=True)[:4]
    key=' '.join(f'{k}x{v}' for k,v in sorted(br.items(),key=lambda x:(-x[1],x[0])))
    cnt[key]+=1
    if len(sys.argv)>3: print(o,d,key)
for k,v in cnt.most_common(40): print(v,k)
