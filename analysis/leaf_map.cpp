// Read n;u-v,... trees. Emit a row for each tree and its distinct neighbors.
// The tree key is the smaller of the two center encodings for bicentral trees.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Key = unsigned long long;
using Mask = unsigned;
struct Tree {
    int n;
    Mask adj[27]{};

    void toggle(int a, int b) {
        adj[a] ^= 1u << b;
        adj[b] ^= 1u << a;
    }
    Key rooted(int v, int parent) const {
        Key child[27], code = 1;
        int count = 0;
        for (Mask a = adj[v]; a; a &= a-1) {
            int u = __builtin_ctz(a);
            if (u != parent) child[count++] = rooted(u, v);
        }
        std::sort(child, child+count);
        for (int i=0; i<count; ++i)
            code = (code << (64-__builtin_clzll(child[i]))) | child[i];
        return code << 1;
    }
    Key canonical(Mask live, int &diam) const {
        diam = 0;
        while (__builtin_popcount(live)>2) {
            Mask leaves = 0;
            for (Mask a=live; a; a &= a-1)
                if (__builtin_popcount(adj[__builtin_ctz(a)] & live)==1)
                    leaves |= a & -a;
            assert(leaves);
            live ^= leaves;
            diam += 2;
        }
        Key k = rooted(__builtin_ctz(live), -1);
        if (live & (live-1)) {
            ++diam;
            k = std::min(k, rooted(31-__builtin_clz(live), -1));
        }
        return k;
    }
    void emit() {
        int diam, scratch, leaves=0, hub=0, legs=0;
        Mask all = (1u<<n)-1;
        Key self = canonical(all, diam);
        std::vector<Key> cores, near;
        for (int v=0; v<n; ++v) {
            int deg = __builtin_popcount(adj[v]);
            hub = std::max(hub, deg);
            int arms=0;
            for (Mask a=adj[v]; a; a &= a-1) {
                int u = __builtin_ctz(a);
                if (__builtin_popcount(adj[u])==2 &&
                    __builtin_popcount(adj[__builtin_ctz(adj[u] ^ (1u<<v))])==1) ++arms;
            }
            legs = std::max(legs, arms);
            if (deg!=1) continue;
            ++leaves;
            int p=__builtin_ctz(adj[v]);
            toggle(p,v);
            Key core=canonical(all ^ (1u<<v),scratch);
            if (std::find(cores.begin(), cores.end(), core)==cores.end()) {
                cores.push_back(core);
                for (int u=0; u<n; ++u) if (u!=v && u!=p) {
                    toggle(u,v);
                    Key k=canonical(all,scratch);
                    if (k!=self) near.push_back(k);
                    toggle(u,v);
                }
            }
            toggle(p,v);
        }
        std::sort(near.begin(), near.end());
        near.erase(std::unique(near.begin(),near.end()),near.end());
        Key header[]={self,Key(diam),Key(leaves),Key(hub),Key(legs),near.size()};
        #pragma omp critical
        {
            if (fwrite(header,8,6,stdout)!=6 ||
                fwrite(near.data(),8,near.size(),stdout)!=near.size()) std::abort();
        }
    }
};
int main() {
    std::vector<Tree> trees;
    char line[4096];
    while (fgets(line,sizeof line,stdin)) {
        Tree t{};
        char *p=line;
        t.n=strtol(p,&p,10);
        assert(t.n>=3 && t.n<=27 && *p==';');
        for (int j=1; j<t.n; ++j) {
            int a=strtol(p+1,&p,10);
            assert(*p=='-');
            int b=strtol(p+1,&p,10);
            assert(a>=0 && b>=0 && a<t.n && b<t.n && a!=b);
            t.toggle(a,b);
        }
        assert(*p=='\n');
        trees.push_back(t);
    }
    #pragma omp parallel for schedule(dynamic,32)
    for (size_t i=0; i<trees.size(); ++i) trees[i].emit();
    return ferror(stdin) || fflush(stdout);
}
