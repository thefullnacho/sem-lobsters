// Capped edge-first alpha-labeling search for trees of order up to 31, emitting graceful,
// odd-graceful and super edge-magic labelings from each alpha-labeling found.
//
// g++ -O3 -march=native -std=c++17 -fopenmp alpha_edge.cpp -o alpha_edge
// ./alpha_edge N CAP ORDER RESTARTS [--text] [--rows] [--style K] [--cert FILE] < trees
//   N        order of every input tree (at most 31)
//   CAP      search nodes per attempt
//   ORDER    0: fixed value order m,1,m-1,2,...   1: fewest placements first
//   RESTARTS attempts; attempt k alternates orientation and, for k>0, rotates the
//            label and vertex scans by key-seeded random offsets
//   input    native uint64 keys (1 opens a vertex, 0 closes it, bit 2N-1 first), or with
//            --text lines "N;u-v,u-v,..." as written by gen_layout
//   stdout   default: each unresolved tree as an "N;u-v,..." line, ready for the next stage
//            --rows: CSV key,status,attempts,nodes,lambda,labels for every tree
//   --style  bit flags, default 0: 1 takes values 1, m, 2, m-1, ... in order 0; 2 tries
//            label pairs middle-out; 4 scans free edges lowest degree first (as in
//            Brinkmann's multi_alphadeficit); 8 keeps one of each pair of labelings related
//            by reversal inside the classes (32: keep the other one); 16 breaks degree ties by
//            breadth-first order
//   --cert   append one binary record per resolved tree: uint64 key, then N label bytes
//            (alpha labels in key preorder)
// The key of a text tree is its preorder code from vertex 0, which also seeds restarts.
// status 1 = alpha found and all three derived labelings verified, 0 = unresolved within
// the caps (not a proof that no alpha-labeling exists).
//
// Search: the lower class takes labels 0..lam, the upper class lam+1..m. Choose an unused
// edge value d, then a pair a, a+d and an edge to carry it, labeling any unlabeled
// endpoints. Leaves hanging from one vertex are interchangeable, so only the first
// unlabeled one is tried.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <string>
#include <vector>
using U = uint64_t;
using Mask = uint32_t;
constexpr int MAXN = 31;
int N = 25, M = 24;
constexpr Mask BAD = ~0u;

struct Alpha {
    Mask adj[MAXN]{}, leaf = 0, low = 0;
    U key = 0;
    int lab[MAXN], inv[MAXN], parent_of[MAXN], volg[MAXN], pos[MAXN], lam = 0, order = 0, rot = 0, vrot = 0;
    int style = 0;  // 1: value 1 first; 2: middle-out pairs; 4: free edges scanned lowest degree first
    unsigned nodes = 0, cap = 0;

    explicit Alpha(U code) : key(code) {
        int stack[MAXN], depth = 0, n = 0;
        for (int i = 2 * N - 1; i >= 0; --i) {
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
        finish();
    }
    // Parse "N;u-v,u-v,...". Returns false on a malformed line or a non-tree.
    bool parse(const char* line) {
        char* end;
        if (std::strtol(line, &end, 10) != N || *end != ';') return false;
        int edges = 0;
        for (const char* p = end + 1; *p && *p != '\n';) {
            int u = std::strtol(p, &end, 10);
            if (*end != '-') return false;
            int v = std::strtol(end + 1, &end, 10);
            if (u < 0 || v < 0 || u >= N || v >= N || u == v || (adj[u] >> v & 1)) return false;
            adj[u] |= 1u << v; adj[v] |= 1u << u; ++edges;
            p = *end == ',' ? end + 1 : end;
            if (*end != ',' && *end && *end != '\n') return false;
        }
        if (edges != M) return false;
        // Preorder code from vertex 0; also confirms the graph is connected.
        int stack[MAXN], next[MAXN]{}, depth = 1, seen = 1, bits = 0;
        Mask visited = 1;
        stack[0] = 0;
        key = 1;
        bits = 1;
        while (depth) {
            int v = stack[depth - 1];
            Mask c = adj[v] & ~visited & ~((1u << next[v]) - 1);
            if (c) {
                int w = __builtin_ctz(c);
                next[v] = w + 1;
                visited |= 1u << w; ++seen;
                key = key << 1 | 1; ++bits;
                stack[depth++] = w;
            } else {
                key <<= 1; ++bits;
                --depth;
            }
        }
        if (seen != N || bits != 2 * N) return false;
        finish();
        return true;
    }
    Alpha() = default;
    void scan_order() {
        // Degree-ascending scan order. Ties: higher index first, or with style 16 later
        // in breadth-first order from vertex 0 first (as in Brinkmann's program).
        int bfs[MAXN], rank_bfs[MAXN], h = 0, t = 1;
        Mask seen = 1;
        bfs[0] = 0;
        while (h < t) {
            int v = bfs[h++];
            for (Mask a = adj[v] & ~seen; a; a &= a - 1) { bfs[t++] = __builtin_ctz(a); seen |= a & -a; }
        }
        for (int k = 0; k < N; k++) rank_bfs[bfs[k]] = k;
        for (int v = 0; v < N; v++) volg[v] = v;
        bool by_bfs = style & 16;
        std::sort(volg, volg + N, [&](int x, int y) {
            int dx = __builtin_popcount(adj[x]), dy = __builtin_popcount(adj[y]);
            if (dx != dy) return dx < dy;
            return by_bfs ? rank_bfs[x] > rank_bfs[y] : x > y;
        });
        for (int k = 0; k < N; k++) pos[volg[k]] = k;
    }
    void finish() {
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
        // Reversing labels inside each class (a -> lam-a, b -> m+lam+1-b) maps alpha-labelings
        // to alpha-labelings and swaps the vertices holding 0 and lam: keep one of each pair.
        if ((style & 8) && inv[0] >= 0 && inv[lam] >= 0 && (inv[0] > inv[lam]) != bool(style & 32)) return false;
        int d = -1;
        if (order == 0) {
            for (int k = 0; k < M; k++) {
                int v = (k % 2 == 0) == bool(style & 1) ? k / 2 + 1 : M - k / 2;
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
            int a;
            if (style & 2) {
                // Middle-out: from the middle pair up to the highest lower label, then down.
                int i = (k + rot) % span, h = span / 2;
                a = hi - (i <= h ? h - i : i);
            } else {
                a = lo + (k + rot) % span;
            }
            int b = a + d;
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
            } else if (style & 4) {
                // Scan free vertices lowest degree first; each edge from its earlier endpoint.
                Mask seen_leaf_parent = 0;
                for (int k = 0; k < N; k++) {
                    int s = volg[(k + vrot) % N];
                    if (!(free >> s & 1)) continue;
                    if (leaf >> s & 1) {
                        Mask pbit = 1u << parent_of[s];
                        if (seen_leaf_parent & pbit) continue;
                        seen_leaf_parent |= pbit;
                    }
                    bool lower = low >> s & 1;
                    int xs = lower ? a : b, xt = lower ? b : a;
                    Mask nu = place(s, xs, used);
                    if (nu == BAD) continue;
                    lab[s] = xs; inv[xs] = s;
                    for (Mask c = adj[s] & free & ~(1u << s); c; c &= c - 1) {
                        int t = __builtin_ctz(c);
                        // Rank in the rotated scan; the edge belongs to its earlier endpoint.
                        if ((pos[t] - vrot + N) % N < k) continue;
                        Mask nv = place(t, xt, nu);
                        if (nv == BAD) continue;
                        lab[t] = xt; inv[xt] = t;
                        if (dfs(nv, free & ~(1u << s) & ~(1u << t))) return true;
                        lab[t] = -1; inv[xt] = -1;
                        if (nodes > cap) break;
                    }
                    lab[s] = -1; inv[xs] = -1;
                    if (nodes > cap) return false;
                }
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
        scan_order();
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
    int og[MAXN], sem[MAXN];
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

struct Row { U key; int status, attempts; unsigned nodes, lam; uint8_t lab[MAXN]; };

int style_flag = 0;

Row solve(Alpha& t, unsigned cap, int order, int restarts) {
    t.order = order;
    t.style = style_flag;
    t.cap = cap;
    Row r{t.key, 0, 0, 0, 0, {}};
    U state = t.key ^ 0x9e3779b97f4a7c15ULL;
    // Complementing labels swaps the classes, so one orientation suffices. Restarts
    // alternate orientation and rotate the label and vertex scans only to vary the path.
    for (int k = 0; k < restarts && !r.status; k++) {
        int rot = 0, vrot = 0;
        if (k) {
            state ^= state << 13; state ^= state >> 7; state ^= state << 17;
            rot = int(state % N); vrot = int((state >> 32) % N);
        }
        ++r.attempts;
        if (t.attempt(k % 2 == 0, rot, vrot)) {
            if (!verify(t)) std::abort();
            r.status = 1;
        }
    }
    r.nodes = t.nodes;
    r.lam = t.lam;
    // Labels in key preorder, so a record reads back from its key alone.
    if (r.status) {
        int stack[MAXN], next[MAXN]{}, depth = 1, k = 0;
        Mask visited = 1;
        stack[0] = 0;
        r.lab[k++] = uint8_t(t.lab[0]);
        while (depth) {
            int v = stack[depth - 1];
            Mask c = t.adj[v] & ~visited & ~((1u << next[v]) - 1);
            if (!c) { --depth; continue; }
            int w = __builtin_ctz(c);
            next[v] = w + 1;
            visited |= 1u << w;
            r.lab[k++] = uint8_t(t.lab[w]);
            stack[depth++] = w;
        }
    }
    return r;
}

void edges_text(const Alpha& t, std::string& out) {
    out += std::to_string(N) + ';';
    bool first = true;
    for (int v = 0; v < N; v++)
        for (Mask a = t.adj[v] & ~((2u << v) - 1); a; a &= a - 1) {
            if (!first) out += ',';
            first = false;
            out += std::to_string(v) + '-' + std::to_string(__builtin_ctz(a));
        }
    out += '\n';
}

int main(int argc, char** argv) {
    if (argc < 5) {
        fputs("usage: alpha_edge N CAP ORDER RESTARTS [--text] [--rows] [--style K] [--cert FILE] < trees\n", stderr);
        return 2;
    }
    N = std::atoi(argv[1]);
    M = N - 1;
    if (N < 3 || N > MAXN) { fputs("N must be 3..31\n", stderr); return 2; }
    unsigned cap = std::strtoul(argv[2], nullptr, 10);
    int order = std::atoi(argv[3]), restarts = std::atoi(argv[4]);
    bool text = false, rows_out = false;
    FILE* cert = nullptr;
    for (int i = 5; i < argc; i++) {
        if (!std::strcmp(argv[i], "--text")) text = true;
        else if (!std::strcmp(argv[i], "--rows")) rows_out = true;
        else if (!std::strcmp(argv[i], "--style") && i + 1 < argc) style_flag = std::atoi(argv[++i]);
        else if (!std::strcmp(argv[i], "--cert") && i + 1 < argc) {
            cert = std::fopen(argv[++i], "ab");
            if (!cert) { perror(argv[i]); return 2; }
        } else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    constexpr size_t B = 1 << 16;
    std::vector<U> keys(B);
    std::vector<std::string> lines(B);
    std::vector<Row> rows(B);
    std::vector<Alpha> trees(B);
    std::vector<std::string> left(B);
    std::vector<uint8_t> rec;
    U total = 0, solved = 0, nodes = 0;
    timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    if (rows_out) puts("key,status,attempts,nodes,lambda,labels");
    char* buf = nullptr;
    size_t cap_buf = 0;
    bool bad = false;
    for (;;) {
        size_t n = 0;
        if (text) {
            ssize_t len;
            while (n < B && (len = getline(&buf, &cap_buf, stdin)) > 0) lines[n++].assign(buf, len);
        } else {
            n = fread(keys.data(), sizeof(U), B, stdin);
        }
        if (!n) break;
        #pragma omp parallel for schedule(dynamic, 1)
        for (size_t j = 0; j < n; j++) {
            trees[j] = Alpha();
            if (text) { if (!trees[j].parse(lines[j].c_str())) { bad = true; continue; } }
            else trees[j] = Alpha(keys[j]);
            rows[j] = solve(trees[j], cap, order, restarts);
            left[j].clear();
            if (!rows[j].status && !rows_out) edges_text(trees[j], left[j]);
        }
        if (bad) { fputs("malformed input tree\n", stderr); return 1; }
        rec.clear();
        for (size_t j = 0; j < n; j++) {
            const Row& r = rows[j];
            total++; solved += r.status; nodes += r.nodes;
            if (rows_out) {
                printf("%llu,%d,%d,%u,%u", (unsigned long long)r.key, r.status, r.attempts, r.nodes, r.lam);
                for (int v = 0; v < N; v++) printf(v ? " %d" : ",%d", r.status ? r.lab[v] : -1);
                putchar('\n');
            } else if (!r.status) {
                fputs(left[j].c_str(), stdout);
            }
            if (cert && r.status) {
                const uint8_t* k = reinterpret_cast<const uint8_t*>(&r.key);
                rec.insert(rec.end(), k, k + 8);
                rec.insert(rec.end(), r.lab, r.lab + N);
            }
        }
        if (cert && !rec.empty() && fwrite(rec.data(), 1, rec.size(), cert) != rec.size()) return 3;
    }
    if (cert && fclose(cert)) return 3;
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double s = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    fprintf(stderr, "%llu trees, %llu solved, %llu unresolved, %.1f nodes/tree, %.2f s wall\n",
            (unsigned long long)total, (unsigned long long)solved,
            (unsigned long long)(total - solved), total ? double(nodes) / total : 0.0, s);
    return ferror(stdin) ? 1 : 0;
}
