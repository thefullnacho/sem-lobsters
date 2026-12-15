"""alpha_sat.py plus three optional speedups, each sound on its own and together.

usage: alpha_sat_fast.py SECONDS WORKERS [--no-prefilter] [--no-mirror] [--no-sum] < trees
Same input and output format as alpha_sat.py. Lines decided without the solver carry the
reason in the labels field: UNSAT;0;<reason>;<line>.

1. Prefilter (alpha_prefilter.py): proved non-alpha families, decided with no search.

2. Mirror symmetry break. alpha_sat.py fixes the class of vertex 0 as the low one, with
   labels 0..lam, and the high class takes lam+1..m. The mirror u -> lam - u on low labels
   and u -> m + lam + 1 - u on high labels keeps both classes and sends an edge value d to
   m + 1 - d, so it maps alpha-labelings to alpha-labelings. In every alpha-labeling the
   edge of value m joins the labels 0 and m, and the edge of value 1 joins lam and lam + 1.
   The mirror swaps these two pairs of vertices. Let phi be an automorphism-invariant
   vertex class (its canonical rooted code). Require
       (phi(v@0), phi(v@m)) >= (phi(v@lam), phi(v@lam+1))   lexicographically.
   Exactly one of f and its mirror satisfies it, or both if the pairs tie. The condition is
   invariant under automorphisms, so it can be combined with alpha_sat.py's ordering of
   isomorphic siblings: take any labeling, mirror it if needed, then sort the siblings.

3. Sum equation. The edge values 1..m add to m(m+1)/2, and that sum is
   sum_high deg(v) f(v) - sum_low deg(v) f(v). The labels of each class are a fixed set, so
   for constants cl, ch, sum_high (deg - ch) f - sum_low (deg - cl) f is a fixed number T.
   Before encoding, a reachability pass over the label ranges (ignoring distinctness) tries
   (cl, ch) in {0, 1}^2: if T is unreachable for any choice, the tree has no
   alpha-labeling. That contains the parity lemma. Otherwise the (1, 1) equation, in which
   leaves drop out, is added as a layered sum automaton over the internal vertices.
"""
import multiprocessing as mp
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

import alpha_sat
from alpha_prefilter import reason as prefilter_reason

OPTS = {"prefilter": True, "mirror": True, "sum": True}


def codes(n, adj):
    """Canonical code of the tree rooted at each vertex: equal iff same automorphism orbit."""
    memo = {}

    def rooted(v, p):
        key = (v, p)
        if key not in memo:
            memo[key] = "(" + "".join(sorted(rooted(w, v) for w in adj[v] if w != p)) + ")"
        return memo[key]

    sys.setrecursionlimit(10000)
    full = [rooted(v, -1) for v in range(n)]
    rank = {c: i for i, c in enumerate(sorted(set(full)))}
    return [rank[c] for c in full]


def sum_terms(n, adj, side, rng, cl, ch):
    m = n - 1
    lam = max(l for v in range(n) if side[v] == 0 for l in rng[v])
    high_sum = sum(range(lam + 1, m + 1))
    low_sum = sum(range(0, lam + 1))
    target = m * (m + 1) // 2 - ch * high_sum + cl * low_sum
    terms = []
    for v in range(n):
        w = (len(adj[v]) - ch) if side[v] == 1 else -(len(adj[v]) - cl)
        if w:
            terms.append((v, w))
    return terms, target


def reach(terms, rng, target):
    """Layered reachable partial sums that can still hit target, or None if impossible."""
    fwd = [{0}]
    for v, w in terms:
        fwd.append({s + w * l for s in fwd[-1] for l in rng[v]})
    if target not in fwd[-1]:
        return None
    layers = [None] * len(fwd)
    layers[-1] = {target}
    for i in range(len(terms) - 1, -1, -1):
        v, w = terms[i]
        layers[i] = {s for s in fwd[i] if any(s + w * l in layers[i + 1] for l in rng[v])}
    return layers


def encode(n, edges):
    cnf, X, rng, E = alpha_sat.encode(n, edges)
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    side = alpha_sat.colour(n, adj)
    m = n - 1
    lam = max(l for v in range(n) if side[v] == 0 for l in rng[v])
    top = max(abs(x) for c in cnf for x in c)
    counter = [top]

    def new():
        counter[0] += 1
        return counter[0]

    if OPTS["sum"]:
        for cl in (0, 1):
            for ch in (0, 1):
                terms, target = sum_terms(n, adj, side, rng, cl, ch)
                if reach(terms, rng, target) is None:
                    return None, X, rng, E
        terms, target = sum_terms(n, adj, side, rng, 1, 1)
        layers = reach(terms, rng, target)
        S = [{s: new() for s in layer} for layer in layers]
        cnf.append([S[0][0]])
        for i, (v, w) in enumerate(terms):
            for s, var in S[i].items():
                for l in rng[v]:
                    nxt = S[i + 1].get(s + w * l)
                    cnf.append([-var, -X(v, l)] + ([nxt] if nxt else []))
            enc = CardEnc.atmost(
                lits=list(S[i + 1].values()), bound=1, top_id=counter[0], encoding=EncType.seqcounter
            )
            cnf.extend(enc.clauses)
            counter[0] = max(counter[0], enc.nv)

    if OPTS["mirror"]:
        phi = codes(n, adj)
        low = [v for v in range(n) if side[v] == 0]
        high = [v for v in range(n) if side[v] == 1]
        for a in low:
            for c in low:
                if a == c:
                    continue
                if phi[a] < phi[c]:
                    cnf.append([-X(a, 0), -X(c, lam)])
                elif phi[a] == phi[c]:
                    for b in high:
                        for d in high:
                            if b != d and phi[b] < phi[d]:
                                cnf.append([-X(a, 0), -X(c, lam), -X(b, m), -X(d, lam + 1)])
    return cnf, X, rng, E


def solve(line):
    n, edges = alpha_sat.parse(line)
    t = time.time()
    if OPTS["prefilter"]:
        g = [[] for _ in range(n)]
        for u, v in edges:
            g[u].append(v)
            g[v].append(u)
        r = prefilter_reason(g)
        if r:
            return f"UNSAT;{time.time() - t:.2f};{r};{line.strip()}"
    cnf, X, rng, E = encode(n, edges)
    if cnf is None:
        return f"UNSAT;{time.time() - t:.2f};sum;{line.strip()}"
    with Solver(name="cadical153", bootstrap_with=cnf) as s:
        res = s.solve()
        dt = time.time() - t
        if not res:
            return f"UNSAT;{dt:.2f};-;{line.strip()}"
        model = set(l for l in s.get_model() if l > 0)
        lab = [next(l for l in rng[v] if X(v, l) in model) for v in range(n)]
        if not alpha_sat.check(n, E, lab):
            raise SystemExit(f"bad labeling for {line.strip()}")
        return f'SAT;{dt:.2f};{" ".join(map(str, lab))};{line.strip()}'


def _child(line, conn, opts):
    OPTS.update(opts)
    conn.send(solve(line))
    conn.close()


CTX = mp.get_context("forkserver")


def capped(args):
    line, seconds = args
    t = time.time()
    recv, send = CTX.Pipe(duplex=False)
    proc = CTX.Process(target=_child, args=(line, send, dict(OPTS)))
    proc.start()
    send.close()
    if recv.poll(seconds):
        try:
            out = recv.recv()
        except EOFError:
            raise SystemExit(f"solver died on {line.strip()}")
        proc.kill()
        proc.join()
        return out
    proc.kill()
    proc.join()
    return f"T;{time.time() - t:.2f};-;{line.strip()}"


def main():
    seconds, workers = float(sys.argv[1]), int(sys.argv[2])
    for flag in sys.argv[3:]:
        assert flag.startswith("--no-") and flag[5:] in OPTS, flag
        OPTS[flag[5:]] = False
    lines = [l for l in sys.stdin if l.strip()]
    with ThreadPoolExecutor(workers) as pool:
        for out in pool.map(capped, [(l, seconds) for l in lines]):
            print(out, flush=True)


if __name__ == "__main__":
    main()
