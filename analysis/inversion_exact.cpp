// Exhaustive descending difference search for small trees in center-key format.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <utility>
using namespace std;
struct Tree {
    int n=0,lo=0,best=1000,f[20],saved[20];
    pair<int,int> edge[20];
    unsigned prior[20]{};
    explicit Tree(unsigned long long k){
        int path[20],h=0;
        for(int i=63-__builtin_clzll(k);i>=0;--i){
            if(k>>i&1){
                if(n>=20||(!h&&n))abort();
                if(h)edge[n-1]=(h%2?make_pair(path[h-1],n):make_pair(n,path[h-1]));
                if(h%2==0)++lo;
                path[h++]=n++;
            }else if(--h<0)abort();
        }
        if(h||n<2)abort();
        fill_n(f,n,-1);
        // Edges to sibling leaves can be processed in index order by symmetry.
        int deg[20]{};
        for(int i=0;i<n-1;i++){
            ++deg[edge[i].first];
            ++deg[edge[i].second];
        }
        for(int i=0;i<n-1;i++)for(int j=0;j<i;j++){
            auto [v,w]=edge[i];
            auto [p,q]=edge[j];
            if((v==p && deg[w]==1 && deg[q]==1) ||
               (w==q && deg[v]==1 && deg[p]==1))prior[i]|=1u<<j;
        }
    }
    // Fix root low by complementation. Partial low sum is offset by choose(lo,2).
    void search(int d,unsigned edges,unsigned free,int need,int sum){
        int lower=sum;
        unsigned rest=free;
        for(int j=0;j<need;j++,rest&=rest-1)lower+=__builtin_ctz(rest);
        if(lower>=best)return;
        if(!d){
            best=sum;
            copy_n(f,n,saved);
            return;
        }
        unsigned candidates=edges,used=0;
        for(unsigned a=edges;a;a&=a-1){
            auto [v,w]=edge[__builtin_ctz(a)];
            if(f[v]<0||f[w]<0)continue;
            int x=f[w]-f[v];
            if(x<=0||x>d||(used>>x&1))return;
            used|=1u<<x;
            if(x==d)candidates=a&-a;
        }
        for(unsigned a=candidates;a;a&=a-1){
            if(prior[__builtin_ctz(a)]&edges)continue;
            auto [v,w]=edge[__builtin_ctz(a)];
            int l=f[v],r=f[w];
            unsigned low=l<0?free:1u<<l;
            unsigned high=r<0?free:1u<<r;
            for(unsigned p=low&(high>>d);p;p&=p-1){
                int x=__builtin_ctz(p);
                f[v]=x;f[w]=x+d;
                search(d-1,edges^(a&-a),free&~((1u<<x)|(1u<<(x+d))),need-(l<0),sum+(l<0?x:0));
                f[v]=l;f[w]=r;
            }
        }
    }
};
int main(){
    unsigned long long k;
    while(scanf("%llu",&k)==1){
        Tree t(k);
        t.search(t.n-1,(1u<<(t.n-1))-1,(1u<<t.n)-1,t.lo,-t.lo*(t.lo-1)/2);
        if(t.best==1000)abort();
        printf("%llu %d",k,t.best);
        for(int i=0;i<t.n;i++)printf(" %d",t.saved[i]);
        puts("");fflush(stdout);
    }
}
