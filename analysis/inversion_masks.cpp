// Exact small-order gracious minimization, using positive Brinkmann deficits to skip zero.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <utility>
using namespace std;
using M=unsigned;
using Key=unsigned long long;
constexpr int N=24;
struct Search {
    int n=0,lo=0,f[N],u[N],v[N],prev[N]{},branch[N]{};
    M low,high;
    explicit Search(Key k){
        int stack[N],start[N],parent[N]{},h=0;
        Key code[N]{};
        for(int i=63-__builtin_clzll(k);i>=0;--i){
            if(k>>i&1){
                if(n==N||(!h&&n))abort();
                if(h){
                    int p=parent[n]=stack[h-1];
                    u[n]=h%2?p:n;
                    v[n]=h%2?n:p;
                }else parent[n]=-1;
                lo+=!(h%2);
                start[n]=i;
                stack[h++]=n++;
            }else{
                if(!h)abort();
                int a=stack[--h];
                code[a]=(k>>i)&((1ULL<<(start[a]-i+1))-1);
                branch[a]=(1u<<n)-(1u<<a);
                for(int j=1;j<a;j++)if(parent[j]==parent[a]&&code[j]==code[a])prev[a]=j;
            }
        }
        if(h||n<2)abort();
        fill_n(f,n,-1);
    }
    bool search(M edges,M diffs,M free){
        if(!edges)return true;
        // Leave only one representative of each untouched sibling branch.
        M choices=edges;
        for(M a=edges;a;a&=a-1){
            int i=__builtin_ctz(a),p=prev[i];
            if(p&&(edges&branch[p])==M(branch[p])&&(edges&branch[i])==M(branch[i]))
                choices&=~branch[i];
        }
        M used=0;
        for(M a=edges;a;a&=a-1){
            int i=__builtin_ctz(a),l=f[u[i]],r=f[v[i]];
            if(l<0||r<0)continue;
            if(l>=r||!((diffs&~used)>>(r-l)&1))return false;
            used|=1u<<(r-l);
        }
        int big=31-__builtin_clz(diffs),small=__builtin_ctz(diffs);
        int d=(n-1-big<=small)?big:small;
        for(M a=choices;a;a&=a-1){
            int i=__builtin_ctz(a),x=u[i],y=v[i],l=f[x],r=f[y];
            if((used>>d&1)&&(l<0||r<0))continue;
            M left=l<0?low&free:1u<<l,right=r<0?high&free:1u<<r;
            for(M b=left&(right>>d);b;b&=b-1){
                int j=__builtin_ctz(b);
                f[x]=j;f[y]=j+d;
                if(search(edges^(1u<<i),diffs^(1u<<d),free&~((1u<<j)|(1u<<(j+d)))))return true;
                f[x]=l;f[y]=r;
            }
        }
        return false;
    }
    int run(){
        M all=(1u<<n)-1;
        vector<pair<int,M>> masks;
        for(M a=1;a<(1u<<(n-1));a+=2)if(__builtin_popcount(a)==lo){
            int inv=-lo*(lo-1)/2;
            for(M b=a;b;b&=b-1)inv+=__builtin_ctz(b);
            if(inv)masks.emplace_back(inv,a);
        }
        sort(masks.begin(),masks.end());
        for(auto [i,a]:masks){
            low=a;high=all^a;
            if(search(all-1,all-1,all))return i;
        }
        abort();
    }
};
int main(){
    vector<pair<Key,int>> batch;
    Key k;int d;
    while(scanf("%llu%d",&k,&d)==2){if(d<=0)abort();batch.emplace_back(k,d);}
    #pragma omp parallel for schedule(dynamic)
    for(int j=0;j<int(batch.size());j++){
        auto [code,def]=batch[j];
        Search t(code);
        int inv=t.run();
        #pragma omp critical
        {
            printf("%llu %d %d",code,def,inv);
            for(int i=0;i<t.n;i++)printf(" %d",t.f[i]);
            puts("");fflush(stdout);
        }
    }
}
