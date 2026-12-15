// Bounded SEM search for leafy trees of orders 10..31. Input: n;u-v,... (extra fields ignored).
// g++ -O3 -std=c++17 sem_core.cpp -o sem_core
// sem_core SEED MAX_DRAWS [MAX_INTERIOR]. Skipped trees have zero draws. Output: n;edges;labels;draws;leaf_calls;microseconds.
#include <algorithm>
#include <cstdint>
#include <chrono>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
template<int N> struct Tree {
    static constexpr int Q=N-1;
using Bits=unsigned;
static constexpr Bits labels=(1u<<N)-1, sums=(1u<<Q)-1;
    vector<int> adj[N], leaves[N], core, hubs;
    vector<pair<int,int>> inner;
    int f[N]={}, left[N]={}, W=0;
    long long calls=0;
    explicit Tree(string edges){
        stringstream in(edges);
        int u,v,count=0;
        char dash,comma;
        while(in>>u>>dash>>v){
            if(dash!='-'||u<0||v<0||u>=N||v>=N) throw invalid_argument("edge");
            adj[u].push_back(v); adj[v].push_back(u); count++;
            if(!(in>>comma)) break;
            if(comma!=',') throw invalid_argument("separator");
        }
        vector<int> bfs{0};
        Bits seen=1;
        for(size_t i=0;i<bfs.size();i++)
            for(int x:adj[bfs[i]]) if(!(seen>>x&1)){seen|=1u<<x; bfs.push_back(x);}
        if(count!=Q || seen!=labels) throw invalid_argument("not a tree");
        for(int x=0;x<N;x++) if(adj[x].size()>1){
            core.push_back(x);
            for(int y:adj[x]){
                if(adj[y].size()==1) leaves[x].push_back(y);
                else if(y<x) inner.emplace_back(x,y);
            }
            if(!leaves[x].empty()) hubs.push_back(x);
        }
        // Last core vertex is eliminated by the weighted sum congruence.
        auto weight=[&](int x){return gcd(int(adj[x].size())-1,Q);};
        auto pivot=min_element(core.begin(),core.end(),[&](int x,int y){return weight(x)<weight(y);});
        iter_swap(pivot,core.end()-1);
    }
    // The same remaining labels and sums must be covered exactly once.
    // Force a unique parent if possible, otherwise branch on the smallest label.
    bool fill(Bits L,Bits S){
        ++calls;
        if(!L) return !S;
        Bits anyL=0,anyS=0,multiL=0,multiS=0;
        for(int h:hubs) if(left[h]){
            int d=f[h]+1-W;
            Bits fit=L & (d>=0 ? S>>d : S<<(-d));
            if(__builtin_popcount(fit)<left[h]) return false;
            Bits hits=d>=0 ? fit<<d : fit>>(-d);
            multiL|=anyL&fit; multiS|=anyS&hits;
            anyL|=fit; anyS|=hits;
        }
        if(anyL!=L || anyS!=S) return false;
        bool bySum=multiL==L && multiS!=S;
        Bits single=bySum ? S&~multiS : L&~multiL;
        int bit=__builtin_ctz(single?single:L);
        for(int h:hubs) if(left[h]){
            int d=f[h]+1-W;
            int l=bySum?bit-d:bit, s=l+d;
            if(l<0||l>=N||s<0||s>=Q||!(L>>l&1)||!(S>>s&1)) continue;
            int leaf=leaves[h][--left[h]];
            f[leaf]=l+1;
            if(fill(L^(1u<<l),S^(1u<<s))) return true;
            ++left[h];
        }
        return false;
    }
    bool draw(mt19937& rng){
        Bits free=labels;
        // N(N+1)/2 + sum_core (degree-1)*f = Q*W + Q(Q-1)/2.
        int total=2*N-1;
        for(int x:core){
            if(x==core.back()) break;
            int j;
            do j=rng()%N; while(!(free>>j&1));
            free^=1u<<j;
            f[x]=j+1;
            total+=(int(adj[x].size())-1)*f[x];
        }
        int pivot=core.back(), coeff=int(adj[pivot].size())-1;
        for(Bits b=free;b;b&=b-1){
            int j=__builtin_ctz(b);
            int t=total+coeff*(j+1);
            if(t%Q) continue;
            W=t/Q;
            if(W<3||W>N+1) continue;
            f[pivot]=j+1;
            Bits S=sums;
            for(auto [u,v]:inner){
                int s=f[u]+f[v]-W;
                if(s<0||s>=Q||!(S>>s&1)){S=0;break;}
                S^=1u<<s;
            }
            if(!S) continue;
            for(int h:hubs) left[h]=leaves[h].size();
            if(fill(free^(1u<<j),S)) return true;
        }
        return false;
    }
};
#ifndef SEM_CORE_LIBRARY
template<int N>
void solve(const string& edges, unsigned seed, int cap, unsigned limit){
    Tree<N> g(edges);
    if(g.core.size()>limit){
        cout<<N<<";"<<edges<<";;0;0;0\n";
        return;
    }
    mt19937 rng(seed);
    auto start=chrono::steady_clock::now();
    int tries=0;
    bool ok=false;
    while(!ok && tries<cap){++tries;ok=g.draw(rng);}
    auto us=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-start);
    cout<<N<<";"<<edges<<";";
    if(ok) for(int i=0;i<N;i++) cout<<(i?",":"")<<g.f[i];
    cout<<";"<<tries<<";"<<g.calls<<";"<<us.count()<<"\n";
}
// Orders 10..31 (two-digit order field; 32-bit label and sum masks).
template<int K> bool dispatch(int n,const string& edges,unsigned seed,int cap,unsigned limit){
    if constexpr(K>31) return false;
    else {
        if(n==K){ solve<K>(edges,seed,cap,limit); return true; }
        return dispatch<K+1>(n,edges,seed,cap,limit);
    }
}
int main(int argc,char**argv){
    if(argc!=3 && argc!=4) return 2;
    int limit=argc==4?stoi(argv[3]):25;
    if(limit<0 || limit>31) return 2;
    unsigned seed=stoul(argv[1]);
    int cap=stoi(argv[2]);
    if(cap<1) return 2;
    string line;
    while(getline(cin,line)){
        if(line.size()<4 || line[2]!=';') return 2;
        string edges=line.substr(3,line.find(';',3)-3);
        if(!dispatch<10>(stoi(line.substr(0,2)),edges,seed,cap,limit)) return 2;
    }
}
#endif
