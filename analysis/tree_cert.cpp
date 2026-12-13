// g++ -std=c++17 -O3 tree_cert.cpp -o tree_cert
// tree_cert N odd|sem < certificates > binary (native uint64 tree code, nodes)
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <charconv>
using U=uint64_t;
long line;
void check(bool ok){if(!ok){fprintf(stderr,"bad certificate at line %ld\n",line);exit(1);}}
unsigned adj[25];
U encode(int v,int parent){
    U child[25], code=1;
    int k=0;
    for(unsigned b=adj[v];b;b&=b-1){
        int u=__builtin_ctz(b);
        if(u!=parent) child[k++]=encode(u,v);
    }
    std::sort(child,child+k);
    for(int i=0;i<k;i++) code=(code<<(64-__builtin_clzll(child[i])))|child[i];
    return code<<1;
}
// Strip leaves simultaneously. A rooted tree is a balanced bit string
// (1 opens, 0 closes). Take the smaller encoding for a two-centre tree.
U canonical(int n){
    unsigned live=(1u<<n)-1;
    while(__builtin_popcount(live)>2){
        unsigned leaves=0;
        for(unsigned b=live;b;b&=b-1)
            if(__builtin_popcount(adj[__builtin_ctz(b)]&live)==1) leaves|=b&-b;
        check(leaves);
        live^=leaves;
    }
    U a=encode(__builtin_ctz(live),-1);
    return (live&(live-1))?std::min(a,encode(31-__builtin_clz(live),-1)):a;
}
int main(int argc,char**argv){
    check(argc==3);
    int n=atoi(argv[1]);
    bool odd=!strcmp(argv[2],"odd");
    check(n>=2 && n<=25 && (odd||!strcmp(argv[2],"sem")));
    char buf[4096];
    while(fgets(buf,sizeof buf,stdin)){
        ++line;
        const char *p=buf,*end=p+strlen(buf);
        check(end>p && end[-1]=='\n');
        auto number=[&](char sep,int limit){
            unsigned x;
            auto r=std::from_chars(p,end,x);
            check(r.ec==std::errc{} && x<unsigned(limit) && r.ptr<end && *r.ptr==sep);
            p=r.ptr+1;
            return int(x);
        };
        check(number(';',26)==n);
        int a[25],b[25],label[25];
        memset(adj,0,sizeof adj);
        for(int i=0;i<n-1;i++){
            int u=a[i]=number('-',n),v=b[i]=number(i==n-2?';':',',n);
            adj[u]|=1u<<v; adj[v]|=1u<<u;
        }
        // Connectivity with exactly n-1 edges also excludes loops and parallel edges.
        unsigned seen=1,todo=1;
        while(todo){
            unsigned next=adj[__builtin_ctz(todo)]&~seen;
            seen|=next; todo=(todo&(todo-1))|next;
        }
        check(__builtin_popcount(seen)==n);
        U labels=0,values=0;
        for(int i=0;i<n;i++){
            int x=label[i]=number(i==n-1?';':',',odd?2*n-2:n+1);
            check(odd||x>0); labels|=U(1)<<x;
        }
        check(__builtin_popcountll(labels)==n);
        for(int i=0;i<n-1;i++){
            int x=label[a[i]],y=label[b[i]];
            values|=U(1)<<(odd?abs(x-y):x+y);
        }
        U mask=(U(1)<<(n-1))-1;
        // Twice (4^(n-1)-1)/3 sets precisely the odd bits 1 through 2n-3.
        check(odd ? values==((mask+1)*(mask+1)-1)/3*2 : (values>>__builtin_ctzll(values))==mask);
        U nodes=0;
        if(odd || strncmp(p,"caterpillar;",12)!=0){
            auto r=std::from_chars(p,end,nodes);
            check(r.ec==std::errc{} && r.ptr<end && (r.ptr==end-1||(!odd&&*r.ptr==';')));
        }
        // Pack stage in high byte (0 for unstaged records, s0..s3 as 1..4).
        if(!odd && end-p>=4 && end[-4]==';' && end[-3]=='s'){
            check(end[-2]>='0' && end[-2]<='9' && nodes<(U(1)<<56));
            nodes|=U(end[-2]-'0'+1)<<56;
        }
        U out[]={canonical(n),nodes};
        check(fwrite(out,sizeof out,1,stdout)==1);
    }
    check(!ferror(stdin)&&line&&fflush(stdout)==0);
}
