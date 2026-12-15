// g++ -O3 -march=native -fopenmp -std=c++17 graceful25.cpp -o graceful25
// Read native 3x uint64 rows from join_cert, using only the canonical tree code.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
using U=uint64_t;
using Mask=uint32_t;
#ifndef ORDER
#define ORDER 25  // build other orders with -DORDER=K, 4 <= K <= 31
#endif
constexpr int N=ORDER;
static_assert(N>=4 && N<=31);
constexpr int PAD=(8-(34+N)%8)%8;
struct Input { U key,odd,sem; };
struct Record {
    U key,nodes,cpu_ns;
    uint32_t first,attempts;
    uint8_t label[N],root,stage,pad[PAD?PAD:8];
};
static_assert(N!=25 || sizeof(Record)==64);  // order-25 layout unchanged
U now(){
    timespec t;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);
    return U(t.tv_sec)*1000000000+t.tv_nsec;
}
struct Search {
    Mask adj[N]{}, children[N]{}, sibling[N]{};
    int parent[N]{};
    uint8_t label[N]{};
    unsigned nodes=0,limit=0;
    U state;
    unsigned random(){
        state^=state<<13; state^=state>>7; state^=state<<17;
        return unsigned(state);
    }
    // On the canonical rooting only, equal consecutive child subtrees
    // are interchangeable. Expose the next sibling after its predecessor.
    explicit Search(U key):state(key^0x9e3779b97f4a7c15ULL){
        int stack[N],start[N],prev[N]{},depth=0,n=0;
        U code[N]{};
        for(int i=2*N-1;i>=0;--i){
            if(key>>i&1){
                if(n>=N || (!depth && n)) std::abort();
                if(depth){
                    int p=stack[depth-1];
                    parent[n]=p;
                    adj[p]|=1u<<n;
                    adj[n]|=1u<<p;
                }
                start[n]=i;
                stack[depth++]=n++;
            }else{
                if(!depth) std::abort();
                int v=stack[--depth];
                if(!depth) continue;
                int p=parent[v];
                code[v]=(key>>i)&((U(1)<<(start[v]-i+1))-1);
                if(prev[p] && code[prev[p]]==code[v]) sibling[prev[p]]=1u<<v;
                else children[p]|=1u<<v;
                prev[p]=v;
            }
        }
        if(n!=N || depth) std::abort();
    }
    void reroot(int root){
        int q[N]={root},end=1;
        parent[root]=-1;
        for(int i=0;i<end;i++){
            int v=q[i],leaf=-1;
            children[v]=0;
            for(Mask a=adj[v];a;a&=a-1){
                int u=__builtin_ctz(a);
                if(u==parent[v]) continue;
                parent[u]=v;q[end++]=u;sibling[u]=0;
                if(__builtin_popcount(adj[u])==1){
                    if(leaf!=-1) sibling[leaf]=1u<<u;
                    else children[v]|=1u<<u;
                    leaf=u;
                }else children[v]|=1u<<u;
            }
        }
    }
    template<int order>
    bool dfs(int d,Mask frontier,Mask free){
        ++nodes;
        if(!d) return true;
        for(Mask a=frontier;a && nodes<limit;){
            int v;
            if constexpr(order==0) v=31-__builtin_clz(a);
            else if constexpr(order==1) v=__builtin_ctz(a);
            else {
                Mask b=a;
                unsigned skip=random()%__builtin_popcount(a);
                while(skip--) b&=b-1;
                v=__builtin_ctz(b);
            }
            Mask bit=1u<<v;
            a^=bit;
            int f=label[parent[v]];
            Mask choices=free & (((1u<<f)<<d)|((1u<<f)>>d));
            Mask next=(frontier^bit)|children[v]|sibling[v];
            while(choices && nodes<limit){
                int x=__builtin_ctz(choices);
                label[v]=x;
                if(dfs<order>(d-1,next,free^(1u<<x))) return true;
                choices&=choices-1;
            }
        }
        return false;
    }
    template<int order>
    bool attempt(int root,unsigned cap,Record &out){
        label[root]=0;
        nodes=0;limit=cap;
        bool ok=dfs<order>(N-1,children[root],(1u<<N)-2);
        out.nodes+=nodes;
        if(!out.attempts)out.first=nodes;
        ++out.attempts;
        if(ok){
            std::copy(label,label+N,out.label);
            out.root=root;
        }
        return ok;
    }
};
#ifndef GRACEFUL_ROOT_PROBE
Record solve(U key,int mode){
    U start=now();
    Record out{};
    out.key=key;
    Search s(key);
    bool ok=mode==1?s.attempt<1>(0,4096,out):s.attempt<0>(0,4096,out);
    if(ok) out.stage=1;
    for(int j=0;!ok && j<N;j++){
        int root=(j*7+1)%N;
        s.reroot(root);
        ok=s.attempt<0>(root,8192,out);
        if(ok)out.stage=2;
    }
    for(int j=0;!ok && j<256;j++){
        int root=s.random()%N;
        s.reroot(root);
        ok=s.attempt<2>(root,32768,out);
        if(ok)out.stage=3;
    }
    out.cpu_ns=now()-start;
    return out;
}
int main(int argc,char**argv){
    int mode=argc>1?std::atoi(argv[1]):0;
    std::vector<Input> input(1<<18);
    std::vector<Record> output(input.size());
    U totals[4]{},rows=0,nodes=0;
    size_t n;
    while((n=fread(input.data(),sizeof(Input),input.size(),stdin))){
        #pragma omp parallel for schedule(dynamic,128)
        for(size_t i=0;i<n;i++) output[i]=solve(input[i].key,mode);
        for(size_t i=0;i<n;i++){++totals[output[i].stage];nodes+=output[i].nodes;}
        if(fwrite(output.data(),sizeof(Record),n,stdout)!=n || fflush(stdout))return 2;
        rows+=n;
        if(!(rows%(1<<22)) || n<input.size())
            fprintf(stderr,"%llu rows, %llu miss, %llu first, %llu reroot, %llu random; %.1f nodes/row\n",
            (unsigned long long)rows,(unsigned long long)totals[0],(unsigned long long)totals[1],
            (unsigned long long)totals[2],(unsigned long long)totals[3],double(nodes)/rows);
    }
    return ferror(stdin)?2:0;
}
#endif
