// Gracious labels: every edge goes from a local minimum to a local maximum.
// Input: native 64-bit center keys. Output: key, calls, labels in preorder, or -.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using Key = unsigned long long;
using M = unsigned;
constexpr int MAX=31;  // 32-bit label masks; keys are 2n <= 62 bits
struct Search {
    int n, lab[MAX]{},parent[MAX]{},side[MAX]{};
    M adj[MAX]{},child[MAX]{},next[MAX]{};
    unsigned left=0;
    Key state,calls=0;
    explicit Search(Key code,int size):n(size),state(code){
        int path[MAX],h=0,k=0;
        for(int i=2*n-1;i>=0;--i){
            if(code>>i&1){
                if(k>=n||(!h&&k))std::abort();
                if(h){
                    int p=path[h-1];
                    adj[p]|=1u<<k;adj[k]|=1u<<p;
                    side[k]=1-side[p];
                }
                path[h++]=k++;
            }else if(--h<0)std::abort();
        }
        if(k!=n||h)std::abort();
    }
    unsigned rng(){
        state^=state<<13;state^=state>>7;state^=state<<17;
        return unsigned(state);
    }
    void root(int r){
        int queue[MAX]={r},end=1;
        parent[r]=-1;
        for(int j=0;j<end;++j){
            int v=queue[j],leaf=-1;
            child[v]=0;
            for(M a=adj[v];a;a&=a-1){
                int u=__builtin_ctz(a);
                if(u==parent[v])continue;
                parent[u]=v;queue[end++]=u;next[u]=0;
                if(__builtin_popcount(adj[u])==1){
                    if(leaf<0)child[v]|=1u<<u;
                    else next[leaf]=1u<<u;
                    leaf=u;
                }else child[v]|=1u<<u;
            }
        }
    }
    int low,mode;
    bool dfs(int d,M front,M free){
        --left;
        if(!d)return true;
        for(M a=front;a&&left;){
            int v;
            if(mode==0)v=31-__builtin_clz(a);
            else if(mode==1)v=__builtin_ctz(a);
            else{
                M b=a;
                unsigned skip=rng()%__builtin_popcount(a);
                while(skip--)b&=b-1;
                v=__builtin_ctz(b);
            }
            M bit=1u<<v;
            a^=bit;
            int x=lab[parent[v]]+(side[v]==low?-d:d);
            if(unsigned(x)>=unsigned(n)||!(free>>x&1))continue;
            lab[v]=x;
            if(dfs(d-1,(front^bit)|child[v]|next[v],free^(1u<<x)))return true;
        }
        return false;
    }
    bool solve(int tries,int budget){
        for(int j=0;j<tries;++j){
            int r=j<n?(j+1)%n:rng()%n;
            mode=j<n?0:2;
            if(j==0){r=0;mode=1;}
            if(j==n-1)r=1;
            root(r);low=side[r];lab[r]=0;
            left=budget;
            bool ok=dfs(n-1,child[r],(1u<<n)-2);
            calls+=budget-left;
            if(ok)return true;
        }
        return false;
    }
};
#ifndef GRACIOUS_LIBRARY
int main(int argc,char**argv){
    if(argc!=4)return 2;
    int n=std::atoi(argv[1]),tries=std::atoi(argv[2]),budget=std::atoi(argv[3]);
    if(n<3||n>MAX||tries<1||budget<1)return 2;
    std::vector<Key> keys;
    Key k;
    while(std::fread(&k,8,1,stdin))keys.push_back(k);
    int solved=0;
    #pragma omp parallel for schedule(dynamic,16) reduction(+:solved)
    for(size_t i=0;i<keys.size();++i){
        Search s(keys[i],n);
        bool ok=s.solve(tries,budget);
        solved+=ok;
        #pragma omp critical
        {
            std::printf("%llu;%llu;",keys[i],s.calls);
            if(ok)for(int v=0;v<n;++v)std::printf("%d%c",s.lab[v],v+1==n?'\n':' ');
            else puts("-");
        }
    }
    fprintf(stderr,"%d of %zu solved\n",solved,keys.size());
    return ferror(stdin)||fflush(stdout);
}
#endif
