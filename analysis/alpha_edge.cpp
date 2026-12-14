// Capped edge-first alpha-labeling search for order-25 trees, emitting graceful,
// odd-graceful and super edge-magic labelings from each alpha-labeling found.
//
// g++ -O3 -march=native -std=c++17 -fopenmp alpha_edge.cpp -o alpha_edge
// ./alpha_edge CAP ORDER RESTARTS [labels] < keys > out.csv
//   keys     native uint64 tree keys (1 opens a vertex, 0 closes it, bit 49 first)
//   CAP      search nodes per attempt
//   ORDER    0: fixed value order m,1,m-1,2,...   1: fewest placements first
//   RESTARTS attempts; attempt k alternates orientation and, for k>0, rotates the
//            label and vertex scans by key-seeded random offsets
//   labels   also print the alpha labels per tree
// Output rows: key,status,attempts,nodes,lambda[,labels]. status 1 = alpha found and all
// three derived labelings verified, 0 = unresolved within the caps (not a proof of no alpha).
//
// Search: the lower class takes labels 0..lam, the upper class lam+1..m. Choose an unused
// edge value d, then a pair a, a+d and an edge to carry it, labeling any unlabeled
// endpoints. Leaves hanging from one vertex are interchangeable, so only the first
// unlabeled one is tried.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
using U = uint64_t;
using Mask = uint32_t;
constexpr int N = 25, M = 24;
constexpr Mask BAD = ~0u;

struct Alpha {
    Mask adj[N]{}, leaf = 0, low = 0;
    int lab[N], inv[N], parent_of[N], lam = 0, order = 0, rot = 0, vrot = 0;
    unsigned nodes = 0, cap = 0;

    explicit Alpha(U key) {
        int stack[N], depth = 0, n = 0;
        for (int i = 49; i >= 0; --i) {
            if (key >> i & 1) {
                if (n >= N) std::abort();
                if (depth) { int p = stack[depth - 1]; adj[p] |= 1u << n; adj[n] |= 1u << p; }
                stack[depth++] = n++;
            } else {
                if (!depth) std::abort();
                --depth;
            }
        }
        if (n != N || depth) std::abort();
        for (int v = 0; v < N; v++) if (__builtin_popcount(adj[v]) == 1) leaf |= 1u << v;
        for (int v = 0; v < N; v++) parent_of[v] = __builtin_ctz(adj[v]);
    }
    // Colour classes by BFS from vertex 0; lowerIsZero picks which class is lower.
    void orient(bool lowerIsZero) {
        Mask c0 = 1, seen = 1, frontier = 1;
        int depth = 0;
        while (frontier) {
            Mask next = 0;
            for (Mask f = frontier; f; f &= f - 1) next |= adj[__builtin_ctz(f)];
            next &= ~seen; seen |= next; frontier = next;
            if (++depth % 2 == 0) c0 |= next;
        }
        low = lowerIsZero ? c0 : ((1u << N) - 1) & ~c0;
        lam = __builtin_popcount(low) - 1;
    }
    // Neighbours of v worth trying: every unlabeled non-leaf, plus one unlabeled leaf.
    Mask choices(int v, Mask free) const {
        Mask a = adj[v] & free, l = a & leaf;
        return (a & ~leaf) | (l & -l);
    }
    // Free lower-class vertices worth trying as a lower endpoint: non-leaves, plus the
    // first free leaf of each parent.
    Mask starts(Mask free) const {
        Mask f = free & low, out = f & ~leaf;
        for (Mask l = f & leaf; l; l &= l - 1) {
            int v = __builtin_ctz(l);
            Mask sib = adj[parent_of[v]] & leaf & f;
            if ((sib & -sib) == (1u << v)) out |= 1u << v;
        }
        return out;
    }
    // Visit the bits of c starting at bit vrot, wrapping around.
    template <class F> void each(Mask c, F f) const {
        Mask hi = c & ~((1u << vrot) - 1), lo = c & ((1u << vrot) - 1);
        for (Mask a = hi; a; a &= a - 1) if (!f(__builtin_ctz(a))) return;
        for (Mask a = lo; a; a &= a - 1) if (!f(__builtin_ctz(a))) return;
    }
    // Label v with x. Returns new used-value mask, or BAD on a repeated value.
    Mask place(int v, int x, Mask used) const {
        for (Mask a = adj[v]; a; a &= a - 1) {
            int w = __builtin_ctz(a);
            if (lab[w] < 0) continue;
            Mask bit = 1u << std::abs(x - lab[w]);
            if (used & bit) return BAD;
            used |= bit;
        }
        return used;
    }
    // Ways to place value d: a rough count used to order values.
    int count(int d, Mask free) const {
        int lo = std::max(0, lam + 1 - d), hi = std::min(lam, M - d), c = 0;
        int both = -1;
        for (int a = lo; a <= hi; a++) {
            int u = inv[a], v = inv[a + d];
            if (u >= 0 && v >= 0) continue;
            if (u >= 0) c += __builtin_popcount(choices(u, free));
            else if (v >= 0) c += __builtin_popcount(choices(v, free));
            else {
                if (both < 0) {
                    both = 0;
                    for (Mask f = free & low; f; f &= f - 1) both += __builtin_popcount(choices(__builtin_ctz(f), free));
                }
                c += both;
            }
            if (c > 64) return c;
        }
        return c;
    }
    bool dfs(Mask used, Mask free) {
        if (++nodes > cap) return false;
        if (used == ((1u << N) - 2)) return true;
        int d = -1;
        if (order == 0) {
            for (int k = 0; k < M; k++) {
                int v = k % 2 ? (k + 1) / 2 : M - k / 2;
                if (!(used >> v & 1)) { d = v; break; }
            }
        } else {
            int best = 1 << 30;
            for (int k = 0; k < M; k++) {
                int v = k % 2 ? (k + 1) / 2 : M - k / 2;
                if (used >> v & 1) continue;
                int c = count(v, free);
                if (c < best) { best = c; d = v; if (!c) return false; if (c == 1) break; }
            }
        }
        int lo = std::max(0, lam + 1 - d), hi = std::min(lam, M - d), span = hi - lo + 1;
        for (int k = 0; k < span; k++) {
            int a = lo + (k + rot) % span, b = a + d;
            int u = inv[a], v = inv[b];
            if (u >= 0 && v >= 0) continue;
            if (u >= 0 || v >= 0) {
                int s = u >= 0 ? u : v, x = u >= 0 ? b : a;
                bool found = false;
                each(choices(s, free), [&](int t) {
                    Mask nu = place(t, x, used);
                    if (nu == BAD) return true;
                    lab[t] = x; inv[x] = t;
                    if (dfs(nu, free & ~(1u << t))) { found = true; return false; }
                    lab[t] = -1; inv[x] = -1;
                    return nodes <= cap;
                });
                if (found) return true;
                if (nodes > cap) return false;
            } else {
                bool found = false;
                each(starts(free), [&](int s) {
                    Mask nu = place(s, a, used);
                    if (nu == BAD) return true;
                    lab[s] = a; inv[a] = s;
                    each(choices(s, free), [&](int t) {
                        Mask nv = place(t, b, nu);
                        if (nv == BAD) return true;
                        lab[t] = b; inv[b] = t;
                        if (dfs(nv, free & ~(1u << s) & ~(1u << t))) { found = true; return false; }
                        lab[t] = -1; inv[b] = -1;
                        return nodes <= cap;
                    });
                    if (found) return false;
                    lab[s] = -1; inv[a] = -1;
                    return nodes <= cap;
                });
                if (found) return true;
                if (nodes > cap) return false;
            }
        }
        return false;
    }
    bool attempt(bool lowerIsZero, int rotation, int vertex_rotation) {
        vrot = vertex_rotation;
        orient(lowerIsZero);
        std::fill(lab, lab + N, -1);
        std::fill(inv, inv + N, -1);
        rot = rotation;
        unsigned before = nodes;
        cap = before + cap;
        bool ok = dfs(0, (1u << N) - 1);
        cap -= before;
        return ok;
    }
};

// Check the alpha labels and the three derived labelings from scratch.
bool verify(const Alpha& t) {
    int og[N], sem[N];
    Mask seen = 0, sem_seen = 0;
    U og_seen = 0;
    for (int v = 0; v < N; v++) {
        int x = t.lab[v];
        bool lower = t.low >> v & 1;
        if (x < 0 || x > M || (lower ? x > t.lam : x <= t.lam)) return false;
        og[v] = lower ? 2 * x : 2 * x - 1;
        sem[v] = lower ? t.lam - x + 1 : x + 1;
        if (og[v] < 0 || og[v] > 2 * M - 1 || sem[v] < 1 || sem[v] > N) return false;
        seen |= 1u << x;
        og_seen |= U(1) << og[v];
        sem_seen |= 1u << (sem[v] - 1);
    }
    if (seen != (1u << N) - 1 || __builtin_popcountll(og_seen) != N || sem_seen != (1u << N) - 1)
        return false;
    Mask diff = 0, odd = 0;
    U sums = 0;
    int edges = 0, smin = 1 << 30;
    for (int v = 0; v < N; v++)
        for (Mask a = t.adj[v]; a; a &= a - 1) {
            int w = __builtin_ctz(a);
            if (w < v) continue;
            ++edges;
            diff |= 1u << std::abs(t.lab[v] - t.lab[w]);
            int o = std::abs(og[v] - og[w]);
            if (o % 2 == 0) return false;
            odd |= 1u << (o / 2);  // 2k+1 -> bit k
            sums |= U(1) << (sem[v] + sem[w]);
            smin = std::min(smin, sem[v] + sem[w]);
        }
    return edges == M && diff == (1u << N) - 2 && odd == (1u << M) - 1 &&
           sums == (((U(1) << M) - 1) << smin);
}

struct Row { U key; int status, attempts; unsigned nodes, lam; int lab[N]; };

Row solve(U key, unsigned cap, int order, int restarts) {
    Alpha t(key);
    t.order = order;
    t.cap = cap;
    Row r{key, 0, 0, 0, 0, {}};
    U state = key ^ 0x9e3779b97f4a7c15ULL;
    // Complementing labels swaps the classes, so one orientation suffices. Restarts
    // alternate orientation and rotate the label and vertex scans only to vary the path.
    for (int k = 0; k < restarts && !r.status; k++) {
        int rot = 0, vrot = 0;
        if (k) {
            state ^= state << 13; state ^= state >> 7; state ^= state << 17;
            rot = int(state % 25); vrot = int((state >> 32) % 25);
        }
        ++r.attempts;
        if (t.attempt(k % 2 == 0, rot, vrot)) {
            if (!verify(t)) std::abort();
            r.status = 1;
        }
    }
    r.nodes = t.nodes;
    r.lam = t.lam;
    std::copy(t.lab, t.lab + N, r.lab);
    return r;
}

int main(int argc, char** argv) {
    if (argc < 4) { fputs("usage: alpha_edge CAP ORDER RESTARTS [labels] < keys\n", stderr); return 2; }
    unsigned cap = std::strtoul(argv[1], nullptr, 10);
    int order = std::atoi(argv[2]), restarts = std::atoi(argv[3]);
    bool labels = argc > 4;
    std::vector<U> keys(1 << 16);
    std::vector<Row> rows(keys.size());
    U total = 0, solved = 0, nodes = 0;
    timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    puts(labels ? "key,status,attempts,nodes,lambda,labels" : "key,status,attempts,nodes,lambda");
    size_t n;
    while ((n = fread(keys.data(), sizeof(U), keys.size(), stdin))) {
        #pragma omp parallel for schedule(dynamic, 64)
        for (size_t j = 0; j < n; j++) rows[j] = solve(keys[j], cap, order, restarts);
        for (size_t j = 0; j < n; j++) {
            const Row& r = rows[j];
            total++; solved += r.status; nodes += r.nodes;
            printf("%llu,%d,%d,%u,%u", (unsigned long long)r.key, r.status, r.attempts, r.nodes, r.lam);
            if (labels) for (int v = 0; v < N; v++) printf(v ? " %d" : ",%d", r.status ? r.lab[v] : -1);
            putchar('\n');
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double s = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    fprintf(stderr, "%llu trees, %llu solved, %llu unresolved, %.1f nodes/tree, %.2f s wall\n",
            (unsigned long long)total, (unsigned long long)solved,
            (unsigned long long)(total - solved), double(nodes) / total, s);
    return ferror(stdin) ? 1 : 0;
}
