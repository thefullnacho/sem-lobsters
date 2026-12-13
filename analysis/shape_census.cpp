// g++ -std=c++17 -O3 -fopenmp shape_census.cpp -o shape_census
// Read matched.bin from join_cert.cpp. Aggregate without storing per-tree features.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <omp.h>

using U = uint64_t;
struct Row { U key, odd, sem; };
struct Stats { U n, late, hard, both, retry; };
constexpr int bins = 5;
struct Table { Stats cell[25][bins][2]{}; };

// A centre-rooted balanced bit string has equal child codes adjacent.
// At odd order a symmetry cannot swap two centres (their halves differ in size).
void count(const Row &r, Table &table, bool deep) {
    struct Frame { int start, run; U prev; };
    Frame stack[25];
    int depth=0, leaves=0, aut=1, repeated=0;
    for(int i=49;i>=0;--i){
        if((r.key>>i)&1){
            if(depth>=25) std::abort();
            stack[depth++]={i,0,0};
        } else {
            if(!depth) std::abort();
            int len=stack[--depth].start-i+1;
            if(len==2) ++leaves;
            if(!depth){
                if(i!=0) std::abort();
                break;
            }
            U code=(r.key>>i)&((U(1)<<len)-1);
            auto &p=stack[depth-1];
            if(code==p.prev){
                aut=std::min(512,aut*(++p.run));
                if(len>2) repeated=1;
            } else {
                p.prev=code;
                p.run=1;
            }
        }
    }
    if(depth || leaves<2 || leaves>24) std::abort();
    int group=(aut>=2)+(aut>=8)+(aut>=64)+(aut>=512);
    auto &s=table.cell[leaves][group][repeated];
    U stage=r.sem>>56;
    if(stage>4) std::abort();
    bool late=stage==0 || stage==4 || (!deep && stage==3);
    bool hard=r.odd>=100000;
    ++s.n; s.late+=late; s.hard+=hard; s.both+=late&&hard; s.retry+=stage==0;
}

int main(int argc,char** argv){
    bool deep=argc==2 && std::string(argv[1])=="--deep";
    if(argc>1 && !deep) return 2;
    std::vector<Table> tables(omp_get_max_threads());
    std::vector<Row> block(1<<19);
    size_t size,total=0;
    while((size=fread(block.data(),sizeof(Row),block.size(),stdin))){
        total+=size;
        #pragma omp parallel for schedule(static)
        for(size_t j=0;j<size;++j) count(block[j],tables[omp_get_thread_num()],deep);
    }
    if(total!=104636890 || ferror(stdin)) return 1;
    puts("leaves,symmetry_bin,repeated_nonleaf,n,sem_late,odd_100k,both,sem_retry");
    for(int l=2;l<=24;l++) for(int a=0;a<bins;a++) for(int b=0;b<2;b++){
        Stats s{};
        for(auto &t:tables){
            auto &x=t.cell[l][a][b];
            s.n+=x.n; s.late+=x.late; s.hard+=x.hard; s.both+=x.both; s.retry+=x.retry;
        }
        if(s.n) printf("%d,%d,%d,%llu,%llu,%llu,%llu,%llu\n",l,a,b,
            (unsigned long long)s.n,(unsigned long long)s.late,
            (unsigned long long)s.hard,(unsigned long long)s.both,(unsigned long long)s.retry);
    }
}
