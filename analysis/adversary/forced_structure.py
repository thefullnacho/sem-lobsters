"""Enumerate ALL alpha labelings (no symmetry breaking) of small family trees and
check the intermediate structure the written proof says is forced. Normalise
each labeling: complement so X = {c,q} u fork leaves is low, then mirror
(X: u -> x-1-u, Y: y -> m+x-y) if q's label is below a = f(c). Then the proof
says:
  (A) every X label 0..a-1 is a fork leaf adjacent to the vertex labelled m;
  (B) q's label is x-1, and the vertex labelled x is p or r;
  (C) either x-1 = a+1 (high side = {q}), or x-1 = a+2 and label a+1 is a fork leaf.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import family_params, family_tree


def all_alpha(N, edges):
    m = N - 1
    adj = [[] for _ in range(N)]
    for u, v in edges: adj[u].append(v); adj[v].append(u)
    col = [-1] * N; col[0] = 0; st = [0]
    while st:
        v = st.pop()
        for w in adj[v]:
            if col[w] < 0: col[w] = 1 - col[v]; st.append(w)
    out = []
    for lowcol in (0, 1):
        x = sum(1 for v in range(N) if col[v] == lowcol)
        lab = [-1] * N; vert = [-1] * (m + 1); used = [False] * (m + 1)

        def ok_assign(v, L):
            ds = []
            for w in adj[v]:
                if lab[w] >= 0:
                    d = abs(lab[w] - L)
                    if used[d] or d in ds: return None
                    ds.append(d)
            return ds

        def rec(d):
            while d >= 1 and used[d]: d -= 1
            if d == 0:
                out.append(lab[:]); return
            for xl in range(max(0, x - d), min(x - 1, m - d) + 1):
                y = xl + d; a, b = vert[xl], vert[y]
                if a >= 0 and b >= 0: continue
                pairs = []
                if a >= 0: pairs = [(None, v) for v in adj[a] if lab[v] < 0]
                elif b >= 0: pairs = [(u, None) for u in adj[b] if lab[u] < 0]
                else: pairs = [(u, v) for u in range(N) if col[u] == lowcol and lab[u] < 0 for v in adj[u] if lab[v] < 0]
                for u, v in pairs:
                    done = []
                    good = True
                    for w, L in ((u, xl), (v, y)):
                        if w is None: continue
                        ds = ok_assign(w, L)
                        if ds is None: good = False; break
                        lab[w] = L; vert[L] = w
                        for dd in ds: used[dd] = True
                        done.append((w, L, ds))
                    if good: rec(d - 1)
                    for w, L, ds in reversed(done):
                        lab[w] = -1; vert[L] = -1
                        for dd in ds: used[dd] = False
        rec(m)
    return out


def main(maxN):
    for N in range(6, maxN + 1):
        total = viol = 0
        for z, bs in family_params(N):
            n_, edges = family_tree(z, bs)
            # vertex roles from family_tree construction order
            c = 0; nxt = 1; forks = []; forkleaves = []
            nxt += z
            for b in bs:
                forks.append(nxt); forkleaves += list(range(nxt + 1, nxt + 1 + b)); nxt += 1 + b
            p, q, r = nxt, nxt + 1, nxt + 2
            X = {c, q, *forkleaves}; x = len(X); m = N - 1
            adj = [set() for _ in range(N)]
            for u, v in edges: adj[u].add(v); adj[v].add(u)
            for f in all_alpha(N, edges):
                total += 1
                if f[c] > x - 1 or any(f[v] > x - 1 for v in X):  # X high: complement
                    f = [m - t for t in f]
                assert all(f[v] <= x - 1 for v in X)
                a = f[c]
                if f[q] < a:  # mirror
                    f = [(x - 1 - t) if v in X else (m + x - t) for v, t in enumerate(f)]
                    a = f[c]
                inv = {t: v for v, t in enumerate(f)}
                A = all(inv[i] in forkleaves and inv[m] in adj[inv[i]] for i in range(a))
                B = f[q] == x - 1 and inv[x] in (p, r)
                C = (x - 1 == a + 1) or (x - 1 == a + 2 and inv[a + 1] in forkleaves)
                if not (A and B and C):
                    viol += 1
                    print("VIOLATION", z, bs, f, A, B, C)
        print(f"N={N}: {total} alpha labelings enumerated, structure violations={viol}", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
