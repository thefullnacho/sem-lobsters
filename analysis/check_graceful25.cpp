// g++ -O3 -fopenmp -std=c++17 check_graceful25.cpp -o check_graceful25
// check_graceful25 matched.bin < graceful.bin > cross.csv
// Independent decoder: store the path of labels, not an adjacency list.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
#include <omp.h>

using U=uint64_t;
using Record=std::array<unsigned char,64>;
using Pair=std::array<U,3>;
struct Cell { U n=0, nodes=0, first=0, random=0; };
using Table=Cell[26][4][2][2];
struct Totals { Table tab{}; };
template<class T> T value(const Record& r,int offset){
    T x;
    std::memcpy(&x,r.data()+offset,sizeof x);
    return x;
}
int inspect(const Record& r,const Pair& p,Totals& counts){
    U key=value<U>(r,0), nodes=value<U>(r,8);
    unsigned first=value<uint32_t>(r,24), attempts=value<uint32_t>(r,28);
    unsigned root=r[57],stage=r[58];
    if(key!=p[0] || key>>49!=1 || root>=25 || r[32+root]!=0) return 1;
    if(!stage || stage>3 || first<25 || first>4096 || nodes<first || !attempts || attempts>282) return 2;
    if(stage!=(attempts==1?1u:attempts<=26?2u:3u) || (stage==1 && (root || nodes!=first))) return 3;
    if(stage==2 && root!=((attempts-2)*7+1)%25) return 4;
    unsigned used=0,diff=0,depth=0,n=0,leaves=0,path[25];
    bool opened=false;
    for(U flag=U(1)<<49;flag;flag>>=1){
        if(key&flag){
            if(n==25 || (n && !depth)) return 5;
            unsigned x=r[32+n++];
            if(x>=25 || (used>>x&1)) return 6;
            used|=1u<<x;
            if(depth){
                unsigned y=path[depth-1];
                diff|=1u<<(x>y?x-y:y-x);
            }
            path[depth++]=x;
            opened=true;
        }else{
            if(!depth) return 7;
            --depth;
            leaves+=opened;
            opened=false;
        }
    }
    if(n!=25 || depth || used!=0x1ffffff || diff!=0x1fffffe || leaves<2) return 8;
    int band=nodes<1000?0:nodes<10000?1:nodes<100000?2:3;
    U s=p[2]>>56;
    if(s>4) return 9;
    auto &c=counts.tab[leaves][band][p[1]>=100000][s!=1 && s!=2];
    ++c.n; c.nodes+=nodes; c.first+=stage==1; c.random+=stage==3;
    return 0;
}
int main(int argc,char**argv){
    if(argc!=2)return 2;
    FILE* old=fopen(argv[1],"rb");
    if(!old)return 2;
    std::vector<Record> cert(1<<18);
    std::vector<Pair> pair(cert.size());
    std::vector<Totals> workers(omp_get_max_threads());
    U total=0,last=0;
    size_t n;
    while((n=fread(cert.data(),sizeof(Record),cert.size(),stdin))){
        if(fread(pair.data(),sizeof(Pair),n,old)!=n)return 3;
        int bad=0;
        #pragma omp parallel for reduction(+:bad)
        for(size_t j=0;j<n;j++){
            int error=inspect(cert[j],pair[j],workers[omp_get_thread_num()]);
            if(error || pair[j][0]<=(j?pair[j-1][0]:last)){
                if(!bad)fprintf(stderr,"row %llu error %d\n",(unsigned long long)(total+j),error);
                ++bad;
            }
        }
        if(bad)return 4;
        last=pair[n-1][0];
        total+=n;
    }
    if(total!=104636890 || ferror(stdin) || fgetc(old)!=EOF || ferror(old))return 5;
    puts("leaves,graceful_band,odd_100k,sem_late,trees,graceful_nodes,first,random");
    for(int l=2;l<=24;l++)for(int b=0;b<4;b++)for(int o=0;o<2;o++)for(int s=0;s<2;s++){
        Cell sum;
        for(const auto &t:workers){
            auto &c=t.tab[l][b][o][s];
            sum.n+=c.n;sum.nodes+=c.nodes;sum.first+=c.first;sum.random+=c.random;
        }
        if(sum.n)printf("%d,%d,%d,%d,%llu,%llu,%llu,%llu\n",l,b,o,s,
            (unsigned long long)sum.n,(unsigned long long)sum.nodes,
            (unsigned long long)sum.first,(unsigned long long)sum.random);
    }
    fprintf(stderr,"checked %llu distinct matching certificates\n",(unsigned long long)total);
}
