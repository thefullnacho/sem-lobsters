"""Label alpha_edge leftovers with the per-problem solvers and check every result.

Usage: python3 alpha_fallback.py LEFT_TXT BIN_DIR [WORKERS] [OUT]
OUT, if given, receives one "problem;N;edges;labels" line per checked labeling.
LEFT_TXT holds "N;u-v,..." lines, all of one order N (25 or 26). BIN_DIR must contain:
  og_direct, og_restart   odd-graceful solvers from the December order-25 run (C sources in
                          notes/odd-graceful-docs.zip, runs/2026-12-09-0833/.../code)
  sem_core                analysis/sem_core.cpp: 65,536 draws (seed 1), then 4,194,304 draws
                          (seed 2) on misses
  sem_direct              then the November worker's direct search on what is left (300 nodes
                          x 100,000 attempts, seed 1; source SHA-256 e370ede8..., notes/sem-core.md)
  graceful25              analysis/graceful25.cpp, used only at order 25
Prints counts, misses and wall time per problem. Every returned labeling is checked here
from scratch.
"""
import os
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

N, M = 25, 24


def edges_of(spec):
    return [tuple(map(int, e.split('-'))) for e in spec.split(',')]


def ok_graceful(E, f):
    return sorted(f) == list(range(N)) and sorted(abs(f[u] - f[v]) for u, v in E) == list(range(1, N))


def ok_odd(E, f):
    return (len(set(f)) == N and min(f) >= 0 and max(f) <= 2 * M - 1 and
            sorted(abs(f[u] - f[v]) for u, v in E) == list(range(1, 2 * M, 2)))


def ok_sem(E, f):
    s = sorted(f[u] + f[v] for u, v in E)
    return sorted(f) == list(range(1, N + 1)) and s == list(range(s[0], s[0] + M))


def key_of(E):
    adj = [[] for _ in range(N)]
    for u, v in E:
        adj[u].append(v)
        adj[v].append(u)
    bits, stack, seen = [], [(0, iter(sorted(adj[0])))], {0}
    bits.append(1)
    while stack:
        v, it = stack[-1]
        w = next((w for w in it if w not in seen), None)
        if w is None:
            bits.append(0)
            stack.pop()
        else:
            seen.add(w)
            bits.append(1)
            stack.append((w, iter(sorted(adj[w]))))
    order = []  # preorder vertex list, matching graceful25's label indices
    stack, seen = [(0, iter(sorted(adj[0])))], {0}
    order.append(0)
    while stack:
        v, it = stack[-1]
        w = next((w for w in it if w not in seen), None)
        if w is None:
            stack.pop()
        else:
            seen.add(w)
            order.append(w)
            stack.append((w, iter(sorted(adj[w]))))
    return int(''.join(map(str, bits)), 2), order


def run(cmd, text):
    return subprocess.run(cmd, input=text, capture_output=True, text=True, check=True).stdout


def odd_chunk(binary_dir, lines):
    out = run([f'{binary_dir}/og_direct', '100000'], ''.join(l + '\n' for l in lines))
    done, retry = {}, []
    for row in out.splitlines():
        n, spec, labels = row.split(';')[:3]
        if labels:
            done[spec] = list(map(int, labels.split(',')))
        else:
            retry.append(f'{n};{spec}')
    if retry:
        out = run([f'{binary_dir}/og_restart', '100000', '200', '1'], ''.join(l + '\n' for l in retry))
        for row in out.splitlines():
            n, spec, labels = row.split(';')[:3]
            if labels:
                done[spec] = list(map(int, labels.split(',')))
    return done


def sem_chunk(binary_dir, lines):
    done, todo = {}, lines
    for cmd in ([f'{binary_dir}/sem_core', '1', '65536', str(N)],
                [f'{binary_dir}/sem_core', '2', '4194304', str(N)],
                [f'{binary_dir}/sem_direct', '300', '100000', '1']):
        if not todo:
            break
        out = run(cmd, ''.join(l + '\n' for l in todo))
        todo = []
        for row in out.splitlines():
            n, spec, labels = row.split(';')[:3]
            if labels:
                done[spec] = list(map(int, labels.replace(' ', ',').split(',')))
            else:
                todo.append(f'{n};{spec}')
    return done


def graceful_all(binary_dir, lines):
    keys, orders = [], []
    for l in lines:
        k, order = key_of(edges_of(l.split(';')[1]))
        keys.append(k)
        orders.append(order)
    blob = b''.join(struct.pack('<QQQ', k, 0, 0) for k in keys)
    out = subprocess.run([f'{binary_dir}/graceful25', '1'], input=blob, capture_output=True,
                         check=True).stdout
    done = {}
    for i, l in enumerate(lines):
        rec = out[64 * i: 64 * i + 64]
        key, stage = struct.unpack_from("<Q", rec)[0], rec[58]
        if key != keys[i]:
            raise RuntimeError('graceful25 output out of order')
        if stage:
            pre = rec[32:57]
            f = [0] * N
            for idx, v in enumerate(orders[i]):
                f[v] = pre[idx]
            done[l.split(';')[1]] = f
    return done


def main():
    left, binary_dir = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count()
    out = open(sys.argv[4], 'w') if len(sys.argv) > 4 else None
    global N, M
    lines = [l.strip() for l in open(left) if l.strip()]
    if not lines:
        print('0 leftover trees')
        return
    N = int(lines[0].split(';')[0])
    M = N - 1
    if N not in (25, 26) or any(int(l.split(';')[0]) != N for l in lines):
        raise SystemExit('all trees must have the same order, 25 or 26')
    print(f'{len(lines)} leftover trees of order {N}')
    chunks = [lines[i::workers] for i in range(workers)]
    report = {}
    problems = [('odd-graceful', ok_odd), ('SEM', ok_sem)]
    if N == 25:
        problems.append(('graceful', ok_graceful))
    else:
        print('graceful: skipped, graceful25 is fixed to order 25')
    for name, check in problems:
        start = time.perf_counter()
        if name == 'graceful':
            done = graceful_all(binary_dir, lines)
        else:
            solver = odd_chunk if name == 'odd-graceful' else sem_chunk
            done = {}
            with ThreadPoolExecutor(workers) as pool:
                for part in pool.map(lambda c: solver(binary_dir, c) if c else {}, chunks):
                    done.update(part)
        wall = time.perf_counter() - start
        bad = sum(not check(edges_of(spec), f) for spec, f in done.items())
        if bad:
            raise RuntimeError(f'{name}: {bad} invalid labelings')
        report[name] = (len(done), len(lines) - len(done), wall)
        if out:
            for spec, f in done.items():
                out.write(f"{name};{N};{spec};{','.join(map(str, f))}\n")
        print(f'{name}: {len(done)} labeled and checked, {len(lines) - len(done)} missed, {wall:.1f} s wall')


if __name__ == '__main__':
    main()
