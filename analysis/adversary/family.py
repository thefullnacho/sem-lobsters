"""Driver for the adversarial review of the diameter-5 pendant-path rule.

Builds trees, runs ./alphadec (compiled from alphadec.c), and re-verifies every
positive answer in Python (independent checker). Written from scratch; does not
import any other repo code.

usage:
  python3 family.py validate MAXN        # paths, caterpillars, all trees <= MAXN
  python3 family.py family MAXN          # every (z, b_1<=..<=b_s) with order <= MAXN
  python3 family.py random COUNT LO HI SEED
"""
import itertools, os, random, subprocess, sys
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
DEC = os.path.join(HERE, "alphadec")


def check_alpha(N, edges, f):
    n = N - 1
    if sorted(f) != list(range(N)):
        return False
    if sorted(abs(f[u] - f[v]) for u, v in edges) != list(range(1, n + 1)):
        return False
    for k in range(n):
        if all(min(f[u], f[v]) <= k < max(f[u], f[v]) for u, v in edges):
            return True
    return False


def to_parent_line(N, edges):
    G = nx.Graph(); G.add_nodes_from(range(N)); G.add_edges_from(edges)
    par = [None] * N
    for u, v in nx.bfs_edges(G, 0):
        par[v] = u
    return f"{N} " + " ".join(str(par[i]) for i in range(1, N))


def run(trees, budget=None):
    """trees: list of (N, edges). returns list of True/False/None."""
    inp = "\n".join(to_parent_line(N, e) for N, e in trees) + "\n"
    args = [DEC] + ([str(budget)] if budget else [])
    out = subprocess.run(args, input=inp, capture_output=True, text=True, check=True).stdout.split("\n")
    res = []
    for (N, edges), line in zip(trees, out):
        t = line.split()
        if t[0] == "1":
            f = list(map(int, t[1:]))
            assert check_alpha(N, edges, f), ("bad certificate", N, edges, f)
            res.append(True)
        elif t[0] == "0":
            res.append(False)
        else:
            res.append(None)
    return res


def family_tree(z, bs):
    """vertex 0 = c; returns (N, edges)."""
    edges = []; nxt = 1
    def new():
        nonlocal nxt
        nxt += 1
        return nxt - 1
    for _ in range(z):
        edges.append((0, new()))
    for b in bs:
        u = new(); edges.append((0, u))
        for _ in range(b):
            edges.append((u, new()))
    p = new(); q = new(); r = new()
    edges += [(0, p), (p, q), (q, r)]
    return nxt, edges


def claim(z, bs):
    s = len(bs)
    return s == 1 or (s == 2 and 1 in bs)


def partitions(total, maxpart=None, minpart=1):
    """non-decreasing tuples of positive ints summing to total"""
    if total == 0:
        yield (); return
    for first in range(minpart, total + 1):
        for rest in partitions(total - first, None, first):
            yield (first,) + rest


def family_params(N):
    # N = 4 + z + s + sum b
    for z in range(0, N):
        rem = N - 4 - z
        for s in range(1, rem + 1):
            B = rem - s
            if B < s:
                continue
            for bs in partitions(B):
                if len(bs) == s:
                    yield z, bs


def is_caterpillar(G):
    H = G.copy(); H.remove_nodes_from([v for v in G if G.degree(v) == 1])
    return H.number_of_nodes() == 0 or (nx.is_tree(H) and max(dict(H.degree()).values(), default=0) <= 2)


def validate(maxN):
    bad = 0
    for N in range(2, maxN + 1):
        trees = [(N, list(T.edges())) for T in nx.nonisomorphic_trees(N)] if N > 2 else [(2, [(0, 1)])]
        res = run(trees)
        stats = {"cat_nonalpha": 0, "d4_noncat_alpha": 0, "nonalpha": 0, "unknown": 0}
        for (n_, e), r in zip(trees, res):
            G = nx.Graph(e)
            if r is None: stats["unknown"] += 1
            if r is False: stats["nonalpha"] += 1
            if is_caterpillar(G) and r is not True: stats["cat_nonalpha"] += 1; bad += 1
            if nx.diameter(G) == 4 and not is_caterpillar(G) and r is not False: stats["d4_noncat_alpha"] += 1; bad += 1
        print(N, len(trees), stats, flush=True)
    print("VALIDATION", "FAIL" if bad else "OK")


def _one(args):
    (z, bs), budget = args
    return run([family_tree(z, bs)], budget)[0]


def family(maxN, budget=None, minN=6, procs=30):
    from multiprocessing import Pool
    pool = Pool(procs)
    for N in range(minN, maxN + 1):
        params = list(family_params(N))
        res = pool.map(_one, [(p, budget) for p in params], chunksize=1)
        dis = [(z, bs, r) for (z, bs), r in zip(params, res) if r != claim(z, bs)]
        na = sum(r is False for r in res)
        print(f"N={N} trees={len(params)} alpha={sum(r is True for r in res)} nonalpha={na} "
              f"unknown={sum(r is None for r in res)} disagreements={dis}", flush=True)


def random_cases(count, lo, hi, seed):
    rng = random.Random(seed)
    cases = []
    for i in range(count):
        N = rng.randint(lo, hi)
        mode = rng.choice(["z0", "zbig", "bigfork", "ones", "mixed", "s2", "s3"])
        rem = N - 4
        if mode == "z0": z = 0
        elif mode == "zbig": z = rng.randint(rem // 2, rem - 2)
        else: z = rng.randint(0, max(0, rem // 3))
        rem -= z
        if mode == "s2": s = 2
        elif mode == "s3": s = 3
        elif mode == "ones": s = rem // 2
        elif mode == "bigfork": s = rng.randint(1, 3)
        else: s = rng.randint(1, max(1, rem // 2))
        if s < 1 or 2 * s > rem:
            continue
        B = rem - s
        bs = [1] * s
        extra = B - s
        if mode == "bigfork":
            bs[0] += extra
        elif mode == "ones":
            bs[-1] += extra
        else:
            for _ in range(extra):
                bs[rng.randrange(s)] += 1
        cases.append((N, mode, z, tuple(sorted(bs))))
    return cases


def random_family(count, lo, hi, seed, budget, procs=30):
    from multiprocessing import Pool
    cases = random_cases(count, lo, hi, seed)
    with Pool(procs) as pool:
        res = pool.map(_one, [((z, bs), budget) for N, mode, z, bs in cases], chunksize=1)
    for (N, mode, z, bs), r in zip(cases, res):
        tag = "OK" if r == claim(z, bs) else ("UNKNOWN" if r is None else "DISAGREE")
        print(f"{tag} N={N} mode={mode} z={z} bs={bs} alpha={r} claim={claim(z, bs)}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "validate": validate(int(sys.argv[2]))
    elif cmd == "family": family(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "0" else None, int(sys.argv[4]) if len(sys.argv) > 4 else 6)
    elif cmd == "random": random_family(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else None)
