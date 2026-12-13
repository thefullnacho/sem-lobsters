// Compare the 50 deterministic starts per tree. Root zero retains the
// production centre symmetry reduction. Other roots collapse sibling leaves.
#define GRACEFUL_ROOT_PROBE
#include "graceful25.cpp"
#include <omp.h>
#include <cstring>

struct Features {
    uint8_t degree, leaves, depth, balance, shortest, branches, max_neighbor, twin,
            size, below, left_degree, right_degree;
};
static_assert(sizeof(Features)==12);
void describe(const Search& g,Features *f){
    int sub[N], depth[N]{},height[N]{};
    std::fill(sub,sub+N,1);
    for(int v=1;v<N;v++)depth[v]=depth[g.parent[v]]+1;
    for(int v=N-1;v>0;v--){
        int p=g.parent[v];
        sub[p]+=sub[v];
        height[p]=std::max(height[p],height[v]+1);
    }
    for(int v=0;v<N;v++){
        auto& x=f[v]; x={};
        x.degree=__builtin_popcount(g.adj[v]);
        x.depth=depth[v]; x.shortest=N; x.size=sub[v]; x.below=height[v];
        x.left_degree=__builtin_popcount(g.adj[__builtin_ctz(g.adj[v])]);
        x.right_degree=__builtin_popcount(g.adj[31-__builtin_clz(g.adj[v])]);
        for(Mask a=g.adj[v];a;a&=a-1){
            int u=__builtin_ctz(a);
            int sz=u<v ? N-sub[v]:sub[u];
            x.balance=std::max<int>(x.balance,sz);
            x.shortest=std::min<int>(x.shortest,sz);
            int d=__builtin_popcount(g.adj[u]);
            x.leaves+=d==1;
            x.max_neighbor=std::max<int>(x.max_neighbor,d);
            if(u>v && g.sibling[u])x.twin++;
        }
        x.branches=x.degree-x.twin;
    }
}
#ifndef START_RULES
struct Scan { Features f[N]; int16_t calls[N][2]; };
static_assert(sizeof(Scan)==400);
Scan scan(U key){
    Search base(key);
    Scan result{};
    describe(base,result.f);
    for(int root=0;root<N;root++){
        Search s=base;
        if(root) s.reroot(root);
        for(int m=0;m<2;m++){
            Record r{};
            bool ok=m?s.attempt<1>(root,4096,r):s.attempt<0>(root,4096,r);
            result.calls[root][m]=ok?int(r.nodes):-int(r.nodes);
            if(ok){
                Mask used=0,diff=0;
                for(int v=0;v<N;v++){
                    used|=1u<<r.label[v];
                    if(v)diff|=1u<<std::abs(r.label[v]-r.label[base.parent[v]]);
                }
                if(used!=0x1ffffff || diff!=0x1fffffe || r.label[root])std::abort();
            }
        }
    }
    return result;
}
int main(){
    std::vector<U> key(8192);
    std::vector<Scan> result(key.size());
    size_t n;
    while((n=fread(key.data(),sizeof(U),key.size(),stdin))){
        #pragma omp parallel for schedule(dynamic,16)
        for(size_t j=0;j<n;j++)result[j]=scan(key[j]);
        if(fwrite(result.data(),sizeof(Scan),n,stdout)!=n)return 2;
    }
    return ferror(stdin)?1:0;
}
#endif
