"""The crowding rule: a near-dominating hub leaves too little room (notes/crowding.md).

Classes A (a vertices) and B (b vertices). Let v in A have degree b-t at position x. Edge sums below x
use only rows below x, sums above x+b-1 only rows above x; t sums are left over ("middle"). Every row
is used, so the low edges' columns total at most the sum of the rows they skip, and likewise above.

simple(A, B): budget(a-1, t), at most t(a-2), bounds the total distance of the non-hub edge ends from the nearer end
of 0..b-1, after discarding the t farthest. Columns sit best as 0, b-1, 1, b-2, ..., largest degree first.
split(A, B): as simple, but the low and high ends are charged apart. An end that skips no row has every
edge on its end column. So if only one end skips rows the columns cost 0, 0, 1, 2, 3, ...; if both do
they cost 0, 0, 1, 1, 2, 2, ... against the best budget for that division of the t skips.
sharp(A, B): the same accounting for each x separately, with exactly x low and a-1-x high edges, by DP.
All return True when the degree pair is proved to have no alpha-labeling.
"""
import sys
from collections import Counter


def simple_one(A, B, d):
    a, b = len(A), len(B)
    t = b - d
    units = []
    for i, e in enumerate(B):
        units += [i // 2] * (e - 1)
    units.sort()
    if t:
        units = units[:-t] if t < len(units) else []
    return sum(units) > budget(a - 1, t)


def budget(size, q):
    """largest total of q distinct rows out of 0..size-1"""
    q = min(q, size)
    return q * (size - 1) - q * (q - 1) // 2


def excess(B, t, weight):
    units = sorted(weight(i) for i, e in enumerate(B) for _ in range(e - 1))
    return sum(units[:max(0, len(units) - t)])


def split_one(A, B, d):
    a, b = len(A), len(B)
    t = b - d
    if excess(B, t, lambda i: max(0, i - 1)) <= budget(a - 1, t):
        return False
    two = max((budget(lo, q) + budget(a - 1 - lo, t - q) for q in range(1, t) for lo in range(1, a - 1)), default=-1)
    return excess(B, t, lambda i: i // 2) > two


def sharp_one(A, B, d):
    a, b = len(A), len(B)
    t = b - d
    cnt = sorted(Counter(B).items())
    ds = [k for k, _ in cnt]
    INF = 10 ** 9
    for x in range((a - 1) // 2 + 1):  # mirror: x and a-1-x are equivalent
        lo, hi = x, a - 1 - x
        # state: (remaining degree counts, hub misses left, low edges left, middle left) -> set of (low, high) cost, Pareto
        bl = [budget(lo, q) for q in range(t + 1)]
        bh = [budget(hi, q) for q in range(t + 1)]
        mxl, mxh = bl[t], bh[t]
        states = {(tuple(c for _, c in cnt), t, lo, t): {(0, 0)}}
        for h in range(b):
            new = {}
            for (left, miss, low, mid), costs in states.items():
                for j, e in enumerate(ds):
                    if not left[j]:
                        continue
                    rest = left[:j] + (left[j] - 1,) + left[j + 1:]
                    for hub in (1, 0):
                        if not hub and not miss:
                            continue
                        n = e - hub
                        # the middle sums are x+h over the columns the hub misses
                        for m in range(min(mid, n) + 1):
                            for l in range(min(low, n - m) + 1):
                                g = n - m - l
                                if l and h >= lo or g and b - 1 - h >= hi:
                                    continue
                                key = (rest, miss - 1 + hub, low - l, mid - m)
                                for cl, ch in costs:
                                    p = (cl + l * h, ch + g * (b - 1 - h))
                                    if p[0] <= mxl and p[1] <= mxh:
                                        new.setdefault(key, set()).add(p)
            states = {}
            for k, v in new.items():
                best, out = INF, set()
                for p in sorted(v):
                    if p[1] < best:
                        best = p[1]
                        out.add(p)
                states[k] = out
        end = states.get(((0,) * len(ds), 0, 0, 0), ())
        if any(cl <= bl[q] and ch <= bh[t - q] for cl, ch in end for q in range(t + 1)):
            return False
    return True


def rule(A, B, one, tmax=99):
    return any(one(P, Q, d) for P, Q in ((A, B), (B, A)) for d in set(P) if 0 <= len(Q) - d <= tmax)


if __name__ == "__main__":
    which = {"simple": simple_one, "split": split_one, "sharp": sharp_one}[sys.argv[1]]
    tmax = int(sys.argv[2]) if len(sys.argv) > 2 else 99
    c = Counter()
    for l in sys.stdin:
        o, _, n, k = l.strip().split(";")
        A, B = (tuple(map(int, s.split(","))) for s in k.split("|"))
        r = rule(A, B, which, tmax)
        c[int(n), o, r] += 1
        if r and o != "BLOCKED":
            sys.exit(f"UNSOUND {n} {k}")
    for n in sorted({n for n, _, _ in c}):
        print(n, "blocked pairs", c[n, "BLOCKED", True] + c[n, "BLOCKED", False], "explained", c[n, "BLOCKED", True], "open pairs", c[n, "OPEN", False])
