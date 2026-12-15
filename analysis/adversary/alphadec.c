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

/* Symmetry: tree rooted at vertex 0; par[], typ[] = rooted-isomorphism class of
 * the subtree below each vertex; cntlab[v] = labelled vertices in v's subtree.
 * Skip candidate x if some ancestor-or-self y of x has a sibling y' < y with
 * typ[y'] == typ[y] and both subtrees wholly unlabelled: swapping the two
 * subtrees is an automorphism fixing every labelled vertex, and normalising
 * top-down always reaches a representative that is not skipped. */
static int par[MAXN], typ[MAXN], cntlab[MAXN];
static int twin_skip(int x) {
    for (int y = x; y != 0; y = par[y]) {
        if (cntlab[y]) return 0;          /* ancestors' subtrees contain y's: also labelled */
        int p = par[y];
        for (int i = 0; i < deg[p]; i++) {
            int w = adj[p][i];
            if (w == par[p] || w >= y) continue;
            if (typ[w] == typ[y] && cntlab[w] == 0) return 1;
        }
    }
    return 0;
}
static void bump(int v, int dlt) { for (;;) { cntlab[v] += dlt; if (v == 0) break; v = par[v]; } }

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
    lab[v] = L; vert[L] = v; bump(v, 1);
    for (int j = 0; j < m; j++) dused[ds[j]] = 1;
    return 1;
}
static void unassign(int v) {
    int L = lab[v];
    for (int i = 0; i < deg[v]; i++) {
        int w = adj[v][i];
        if (lab[w] >= 0) dused[abs(lab[w] - L)] = 0;
    }
    lab[v] = -1; vert[L] = -1; bump(v, -1);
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
                if (col[u] != 0 || lab[u] >= 0) continue;
                for (int i = 0; i < deg[u]; i++) {
                    int v = adj[u][i];
                    if (lab[v] >= 0) continue;
                    if (twin_skip(par[v] == u ? v : u)) continue;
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
        for (int i = 0; i < N; i++) { col[i] = -1; isleaf[i] = (deg[i] == 1); lab[i] = -1; cntlab[i] = 0; }
        {   /* BFS order from 0, parents, then rooted canonical types bottom-up */
            int ord[MAXN], h = 0, t = 0; int seen[MAXN] = {0};
            ord[t++] = 0; seen[0] = 1; par[0] = -1;
            while (h < t) { int v = ord[h++]; for (int i = 0; i < deg[v]; i++) { int w = adj[v][i]; if (!seen[w]) { seen[w] = 1; par[w] = v; ord[t++] = w; } } }
            static char sig[MAXN][4 * MAXN]; static char tab[MAXN][4 * MAXN]; int ntab = 0;
            for (int j = N - 1; j >= 0; j--) {
                int v = ord[j], ch[MAXN], m = 0;
                for (int i = 0; i < deg[v]; i++) if (adj[v][i] != par[v]) ch[m++] = typ[adj[v][i]];
                for (int a2 = 1; a2 < m; a2++) for (int b2 = a2; b2 > 0 && ch[b2 - 1] > ch[b2]; b2--) { int tt = ch[b2]; ch[b2] = ch[b2 - 1]; ch[b2 - 1] = tt; }
                int len = 0; sig[v][len++] = 'x'; sig[v][len] = 0;
                for (int i = 0; i < m; i++) len += sprintf(sig[v] + len, ",%d", ch[i]);
                int found = -1;
                for (int q = 0; q < ntab; q++) if (!strcmp(tab[q], sig[v])) { found = q; break; }
                if (found < 0) { strcpy(tab[ntab], sig[v]); found = ntab++; }
                typ[v] = found;
            }
        }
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
