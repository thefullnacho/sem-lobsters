"""Secondary cross-check only: compare the pendant-path claim with the archived
non-alpha lists ~/graceful25/history.t4xfXA/N.input (format "N;u-v,u-v,...").
For every family tree of order N <= 26, report whether the archive lists it as
non-alpha, and compare with the claim. Uses a self-contained AHU canonical form.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import family_params, family_tree, claim

ARCH = os.path.expanduser("~/graceful25/history.t4xfXA")


def adjlist(N, edges):
    A = [[] for _ in range(N)]
    for u, v in edges:
        A[u].append(v); A[v].append(u)
    return A


def centers(A):
    N = len(A); deg = [len(a) for a in A]
    layer = [v for v in range(N) if deg[v] <= 1]; rem = N
    while rem > 2:
        rem -= len(layer); nl = []
        for v in layer:
            for w in A[v]:
                deg[w] -= 1
                if deg[w] == 1: nl.append(w)
        layer = nl
    return layer


def enc(A, v, p):
    return "(" + "".join(sorted(enc(A, w, v) for w in A[v] if w != p)) + ")"


def canon(N, edges):
    A = adjlist(N, edges); C = centers(A)
    if len(C) == 1:
        return enc(A, C[0], -1)
    a, b = C
    return "E" + "".join(sorted([enc(A, a, b), enc(A, b, a)]))


def diam_is_5(A):
    def far(s):
        dist = {s: 0}; st = [s]
        while st:
            v = st.pop()
            for w in A[v]:
                if w not in dist: dist[w] = dist[v] + 1; st.append(w)
        t = max(dist, key=dist.get); return t, dist[t]
    t, _ = far(0); _, d = far(t); return d == 5


def main(maxN=26):
    for N in range(6, maxN + 1):
        path = os.path.join(ARCH, f"{N}.input")
        nonalpha = set()
        if os.path.exists(path):
            for line in open(path):
                line = line.strip()
                if not line: continue
                n_, es = line.split(";")
                edges = [tuple(map(int, e.split("-"))) for e in es.split(",") if e]
                A = adjlist(int(n_), edges)
                if diam_is_5(A):
                    nonalpha.add(canon(int(n_), edges))
        dis = []; cnt = 0
        for z, bs in family_params(N):
            cnt += 1
            arch_alpha = canon(*family_tree(z, bs)) not in nonalpha
            if arch_alpha != claim(z, bs):
                dis.append((z, bs, arch_alpha))
        print(f"N={N} family={cnt} archive_diam5_nonalpha={len(nonalpha)} disagreements={dis}", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 26)
