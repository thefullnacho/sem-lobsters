// Experimental comparison only. Read 25;edges rows, one fresh RNG per tree.
#define SEM_CORE_LIBRARY
#include "sem_core.cpp"
#include <ctime>
#ifdef __BMI2__
#include <immintrin.h>
#endif
using U=uint64_t;
struct Trial: Tree<25> {
    int parent[25], seq[25], count=0, pivot;
    unsigned last[24]{};
    explicit Trial(const string& e): Tree(e),pivot(core.back()){
        for(int j=0;j<25;j++) last[((adj[pivot].size()-1)*(j+1))%24]|=1u<<j;
        // Traverse the forest left after removing the pivot.
        unsigned seen=1u<<pivot;
        for(int v:core) if(!(seen>>v&1)){
            parent[v]=-1;
            seen|=1u<<v;
            int first=count;
            seq[count++]=v;
            for(int i=first;i<count;i++){
                for(int u:adj[seq[i]]) if(adj[u].size()>1 && !(seen>>u&1)){
                    parent[u]=seq[i]; seen|=1u<<u; seq[count++]=u;
                }
            }
        }
    }
    static int pick(unsigned mask,mt19937& rng){
        unsigned k=rng()%__builtin_popcount(mask);
#ifdef __BMI2__
        return __builtin_ctz(_pdep_u32(1u<<k,mask));
#else
        while(k--) mask&=mask-1;
        return __builtin_ctz(mask);
#endif
    }
    // Available leaf labels for a parent labeled x, under the tentative sum window.
    static int room(int x,unsigned free,U available){
        return __builtin_popcount(free & (available>>(x+1)));
    }
    template<bool prefer>
    bool guided(mt19937& rng){
        int total=49;
        unsigned free=labels;
        U available=U(sums)<<(10+rng()%9);
        for(int i=0;i<count;i++){
            int v=seq[i],p=parent[v];
            unsigned options=free;
            if(p>=0) options&=available>>(f[p]+1);
            if(!options) return false;
            int j=pick(options,rng);
            if(prefer && leaves[v].size()>=2){
                int alt=pick(options,rng);
                if(room(alt+1,free^(1u<<alt),available)>room(j+1,free^(1u<<j),available)) j=alt;
            }
            f[v]=j+1;
            free^=1u<<j;
            total+=(adj[v].size()-1)*f[v];
            if(p>=0) available^=U(1)<<(f[v]+f[p]);
        }
        // Only the true window is used for acceptance.
        for(unsigned b=free&last[(24-total%24)%24];b;b&=b-1){
            int j=__builtin_ctz(b);
            f[pivot]=j+1;
            W=(total+(adj[pivot].size()-1)*(j+1))/24;
            if(W<3 || W>26) continue;
            unsigned S=sums;
            for(auto [u,v]:inner){
                int s=f[u]+f[v]-W;
                if(s<0||s>=24||!(S>>s&1)){S=0;break;}
                S^=1u<<s;
            }
            if(!S) continue;
            for(int h:hubs) left[h]=leaves[h].size();
            if(fill(free^(1u<<j),S)) return true;
        }
        return false;
    }
};
long long cpu(){
    timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return 1000000000LL*t.tv_sec+t.tv_nsec;
}
int main(int argc,char**argv){
    if(argc!=4) return 2;
    int seed=stoi(argv[1]), cap=stoi(argv[2]), mode=stoi(argv[3]);
    if(mode<0||mode>2||cap<1) return 2;
    string line;
    while(getline(cin,line)){
        if(line.substr(0,3)!="25;") return 2;
        auto start=cpu();
        Trial g(line.substr(3));
        mt19937 rng(seed);
        bool ok=false;
        int n=0;
        while(n<cap && !ok){
            n++;
            ok=mode==0?g.draw(rng):mode==1?g.guided<false>(rng):g.guided<true>(rng);
        }
        auto elapsed=cpu()-start;
        cout<<line<<";";
        if(ok) for(int i=0;i<25;i++) cout<<(i?",":"")<<g.f[i];
        cout<<";"<<n<<";"<<g.calls<<";"<<elapsed<<"\n";
    }
}
