"""Machine check of the explicit s=2 construction in notes/diameter5.md
(forks W1 with b leaves, W2 with 1 leaf, z leaves at c, path c-p-q-r).
Labels as written there: W1 leaves 0..b-1, c=b, W2 leaf=b+1, q=b+2, p=b+3,
r=b+4, W2=b+5, W1=m, c's leaves b+6..m-1, m=b+z+6. Checks the full alpha
property with an independent checker, for 1<=b<=B, 0<=z<=Z.
"""
import sys


def check(b, z):
    m = b + z + 6
    lab, edges = {}, []
    W1l = [("w1l", i) for i in range(b)]
    for i, v in enumerate(W1l): lab[v] = i
    lab["c"] = b; lab["w2l"] = b + 1; lab["q"] = b + 2; lab["p"] = b + 3
    lab["r"] = b + 4; lab["W2"] = b + 5; lab["W1"] = m
    cl = [("cl", i) for i in range(z)]
    for i, v in enumerate(cl): lab[v] = b + 6 + i
    edges += [("c", "W1"), ("c", "W2"), ("c", "p"), ("p", "q"), ("q", "r"), ("W2", "w2l")]
    edges += [("W1", v) for v in W1l] + [("c", v) for v in cl]
    N = len(lab)
    assert N == m + 1 and len(edges) == m
    # tree check: connected with N-1 edges
    adj = {v: [] for v in lab}
    for u, v in edges: adj[u].append(v); adj[v].append(u)
    seen = {"c"}; st = ["c"]
    while st:
        v = st.pop()
        for w in adj[v]:
            if w not in seen: seen.add(w); st.append(w)
    assert len(seen) == N
    if sorted(lab.values()) != list(range(m + 1)): return False
    if sorted(abs(lab[u] - lab[v]) for u, v in edges) != list(range(1, m + 1)): return False
    return any(all(min(lab[u], lab[v]) <= k < max(lab[u], lab[v]) for u, v in edges) for k in range(m))


if __name__ == "__main__":
    B, Z = int(sys.argv[1]), int(sys.argv[2])
    bad = [(b, z) for b in range(1, B + 1) for z in range(0, Z + 1) if not check(b, z)]
    print(f"checked b=1..{B}, z=0..{Z}: {B*(Z+1)} cases, failures={bad[:20]} ({len(bad)})")
