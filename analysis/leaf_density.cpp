// Conditional solution census on 25-vertex trees with 10 to 14 leaves.
// Fix all but one interior label uniformly without replacement.
// Enumerate every way to finish, including every value of the omitted label.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
using U = unsigned long long;

struct Probe {
    int d[25]{}, f[25]{}, left[25]{};
    int pivot, W;
    vector<int> core, hubs;
    vector<pair<int,int>> inner;
    U integral=0, distinct=0, viable=0, completions=0, factor=1,shortage=0;

    explicit Probe(const string &line){
        if(line.substr(0,3)!="25;") throw invalid_argument("order");
        istringstream in(line.substr(3));
        int i,j;
        char sep;
        vector<pair<int,int>> edges;
        while(in>>i>>sep>>j){
            if(sep!='-' || i<0 || j<0 || i>=25 || j>=25) throw invalid_argument("edge");
            d[i]++; d[j]++;
            edges.emplace_back(i,j);
            if(!(in>>sep)) break;
            if(sep!=',') throw invalid_argument("separator");
        }
        for(int v=0;v<25;v++) if(d[v]>1) core.push_back(v);
        if(core.size()<11 || core.size()>15 || edges.size()!=24) throw invalid_argument("wrong shape");
        for(auto [a,b]:edges){
            if(d[a]==1) swap(a,b);
            if(d[b]==1) factor*=++left[a];
            else inner.emplace_back(a,b);
        }
        for(int v:core) if(left[v]) hubs.push_back(v);
        auto key=[&](int v){return gcd(d[v]-1,24);};
        auto it=min_element(core.begin(),core.end(),[&](int x,int y){return key(x)<key(y);});
        pivot=*it;
        core.erase(it);
    }

    // Assign the smallest free label to a parent, never to a named leaf.
    U ways(unsigned labels,unsigned sums){
        if(!labels) return sums==0;
        int x=__builtin_ctz(labels)+1;
        U result=0;
        for(int h:hubs) if(left[h]){
            int bit=x+f[h]-W;
            if(bit<0 || bit>=24 || !(sums&(1u<<bit))) continue;
            --left[h];
            result+=ways(labels&(labels-1),sums^(1u<<bit));
            ++left[h];
        }
        return result;
    }
    void sample(mt19937 &gen){
        unsigned labels=(1u<<25)-1;
        int total=49;
        for(int v:core){
            int bit;
            do bit=uniform_int_distribution<int>(0,24)(gen); while(!(labels&(1u<<bit)));
            labels^=1u<<bit;
            f[v]=bit+1;
            total+=(d[v]-1)*f[v];
        }
        for(unsigned rest=labels;rest;rest&=rest-1){
            int bit=__builtin_ctz(rest);
            f[pivot]=bit+1;
            int weighted=total+(d[pivot]-1)*f[pivot];
            if(weighted%24) continue;
            W=weighted/24;
            if(W<3 || W>26) continue;
            ++integral;
            unsigned sums=(1u<<24)-1;
            for(auto [a,b]:inner){
                int s=f[a]+f[b]-W;
                if(s<0 || s>=24 || !(sums&(1u<<s))){sums=0;break;}
                sums^=1u<<s;
            }
            if(!sums) continue;
            ++distinct;
            unsigned available=labels^(1u<<bit);
            bool impossible=false;
            for(int h:hubs){
                int offset=f[h]+1-W;
                unsigned fit=available & (offset>=0?sums>>offset:sums<<(-offset));
                if(__builtin_popcount(fit)<left[h]) impossible=true;
            }
            shortage+=impossible;
            U z=ways(available,sums);
            if(impossible && z) abort();
            viable+=z>0;
            completions+=z;
        }
    }
};

int main(int argc, char **argv){
    unsigned seed=argc>=2 ? stoul(argv[1]) : 20261213;
    bool fans=argc==3 && string(argv[2])=="--fans";
    vector<string> lines;
    string line;
    while(getline(cin,line)) lines.push_back(line);
    if(lines.empty()||lines.size()%2) return 1;
    vector<string> out(lines.size());
    #pragma omp parallel for
    for(size_t i=0;i<lines.size();i+=2){
        Probe a(lines[i]),b(lines[i+1]);
        if(a.core!=b.core || a.pivot!=b.pivot || (!fans && 3*a.factor!=2*b.factor)) abort();
        for(auto *p:{&a,&b}){
            mt19937 gen(seed+i/2);
            for(int j=0;j<16384;j++) p->sample(gen);
            ostringstream row;
            row<<p->integral<<" "<<p->distinct<<" "<<p->viable<<" "<<p->completions<<" "<<p->factor;
            if(fans) row<<" "<<p->shortage;
            out[i+(p==&b)]=row.str();
        }
    }
    for(auto &s:out) cout<<s<<"\n";
}
