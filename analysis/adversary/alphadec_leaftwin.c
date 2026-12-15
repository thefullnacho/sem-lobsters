/* Independent exact alpha-labeling decider for trees (written from scratch
 * for the adversarial review of the diameter-5 pendant-path rule).
 *
 * Input (stdin): one tree per line: "N p1 p2 ... p_{N-1}" where p_i < N is the
 * parent of vertex i (any tree edge list rooted anywhere; p_i need not be < i).
 * Output: one line per tree: "1 f0 f1 ... f_{N-1}" (an alpha labeling),
 * "0" (proved none exists), or "? nodes" if the node budget was exhausted.
 *
 * Method. n = N-1 edges. Colour the tree properly with classes A (colour of
 * vertex 0) and B. Complement f -> n-f maps an alpha labeling with A low to one
 * with A high, so WLOG A is the low class: A gets exactly {0..k}, B gets
 * {k+1..n}, k = |A|-1. Search places differences in decreasing order: the
 * largest unused difference d must be realised by an edge (low x, high x+d)
 * with at least one endpoint still unlabelled. Branch over x and over which
 * vertex receives the free label(s). Twin leaves (unlabelled leaves with the
 * same neighbour) are interchangeable, so only the lowest-indexed one is tried.
 * Every assignment immediately records the differences to already-labelled
 * neighbours, which must be new and distinct. This is exhaustive.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 64
static int N, n, K;
static int adj[MAXN][MAXN], deg[MAXN], col[MAXN], isleaf[MAXN];
static int lab[MAXN], vert[MAXN + 1], dused[MAXN + 1];
static long long nodes, budget;
static int aborted;

static int twin_skip(int v) {
    /* v unlabelled leaf: skip if a smaller-index unlabelled leaf has same neighbour */
    if (!isleaf[v]) return 0;
    int p = adj[v][0];
    for (int i = 0; i < deg[p]; i++) {
        int w = adj[p][i];
        if (w < v && isleaf[w] && lab[w] < 0) return 1;
    }
    return 0;
}

/* assign label L to v; returns 1 if ok (differences recorded), else 0 (nothing changed) */
static int assign(int v, int L) {
    int ds[MAXN], m = 0;
    for (int i = 0; i < deg[v]; i++) {
        int w = adj[v][i];
        if (lab[w] >= 0) {
            int d = abs(lab[w] - L);
            if (dused[d]) return 0;
            for (int j = 0; j < m; j++) if (ds[j] == d) return 0;
            ds[m++] = d;
        }
    }
    lab[v] = L; vert[L] = v;
    for (int j = 0; j < m; j++) dused[ds[j]] = 1;
    return 1;
}
static void unassign(int v) {
    int L = lab[v];
    for (int i = 0; i < deg[v]; i++) {
        int w = adj[v][i];
        if (lab[w] >= 0) dused[abs(lab[w] - L)] = 0;
    }
    lab[v] = -1; vert[L] = -1;
}

static int search(int d) {
    while (d >= 1 && dused[d]) d--;
    if (d == 0) return 1;
    if (++nodes > budget) { aborted = 1; return 0; }
    int xlo = K + 1 - d; if (xlo < 0) xlo = 0;
    int xhi = n - d; if (xhi > K) xhi = K;
    for (int x = xlo; x <= xhi; x++) {
        int y = x + d, a = vert[x], b = vert[y];
        if (a >= 0 && b >= 0) continue;
        if (a >= 0) {            /* give y to an unlabelled B-neighbour of a */
            for (int i = 0; i < deg[a]; i++) {
                int v = adj[a][i];
                if (lab[v] >= 0 || twin_skip(v)) continue;
                if (assign(v, y)) {
                    if (search(d - 1)) return 1;
                    unassign(v);
                    if (aborted) return 0;
                }
            }
        } else if (b >= 0) {     /* give x to an unlabelled A-neighbour of b */
            for (int i = 0; i < deg[b]; i++) {
                int u = adj[b][i];
                if (lab[u] >= 0 || twin_skip(u)) continue;
                if (assign(u, x)) {
                    if (search(d - 1)) return 1;
                    unassign(u);
                    if (aborted) return 0;
                }
            }
        } else {                 /* both free: a fresh edge u(A)-v(B), both unlabelled */
            for (int u = 0; u < N; u++) {
                if (col[u] != 0 || lab[u] >= 0 || twin_skip(u)) continue;
                for (int i = 0; i < deg[u]; i++) {
                    int v = adj[u][i];
                    if (lab[v] >= 0 || twin_skip(v)) continue;
                    if (!assign(u, x)) continue;
                    if (assign(v, y)) {
                        if (search(d - 1)) return 1;
                        unassign(v);
                    }
                    unassign(u);
                    if (aborted) return 0;
                }
            }
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    budget = argc > 1 ? atoll(argv[1]) : 2000000000LL;
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        char *p = line; int off;
        if (sscanf(p, "%d%n", &N, &off) != 1) continue;
        p += off; n = N - 1;
        memset(deg, 0, sizeof deg);
        for (int i = 1; i < N; i++) {
            int q; sscanf(p, "%d%n", &q, &off); p += off;
            adj[i][deg[i]++] = q; adj[q][deg[q]++] = i;
        }
        for (int i = 0; i < N; i++) { col[i] = -1; isleaf[i] = (deg[i] == 1); lab[i] = -1; }
        int st[MAXN], sp = 0; col[0] = 0; st[sp++] = 0;
        while (sp) { int v = st[--sp]; for (int i = 0; i < deg[v]; i++) { int w = adj[v][i]; if (col[w] < 0) { col[w] = 1 - col[v]; st[sp++] = w; } } }
        int a = 0; for (int i = 0; i < N; i++) a += (col[i] == 0);
        K = a - 1;
        for (int i = 0; i <= n; i++) { vert[i] = -1; dused[i] = 0; }
        nodes = 0; aborted = 0;
        if (N == 1) { printf("1 0\n"); continue; }
        int r = search(n);
        if (r) { printf("1"); for (int i = 0; i < N; i++) printf(" %d", lab[i]); printf("\n"); }
        else if (aborted) printf("? %lld\n", nodes);
        else printf("0\n");
        fflush(stdout);
    }
    return 0;
}
