// g++ -std=c++17 -O3 -fopenmp join_cert.cpp -o join_cert
// Run in the working directory described in notes/certificate-comparison.md.
#include <parallel/algorithm>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <stdexcept>
#include <string>
using namespace std;
struct Row { uint64_t key, cost; };
void require(bool pass, string msg){if(!pass) throw runtime_error(msg);}
void load(vector<Row>& a, string file, size_t count){
    FILE* f=fopen(file.c_str(),"rb");
    require(f,file);
    size_t start=a.size();
    a.resize(start+count);
    require(fread(a.data()+start,sizeof(Row),count,f)==count && fgetc(f)==EOF && !ferror(f),file);
    fclose(f);
}
void order(vector<Row>& a){
    __gnu_parallel::sort(a.begin(),a.end(),[](Row x,Row y){return x.key<y.key;});
    for(size_t i=1;i<a.size();i++) require(a[i-1].key<a[i].key,"duplicate");
}
int main(){
    const int counts[]={1301,3159,7741,19320,48629,123867,317955,823065,
                        2144505,5623756,14828074,39299897};
    for(int n=13;n<=24;n++){
        vector<Row> rows;
        load(rows,"codes/cert_n"+to_string(n)+".txt.gz.bin",counts[n-13]);
        order(rows);
        printf("%d distinct %zu\n",n,rows.size());
    }
    vector<Row> odd,sem;
    odd.reserve(104636890); sem.reserve(104636890);
    for(int i=0;i<105;i++){
        string id=to_string(1000+i).substr(1);
        int count=i==104?636890:1000000;
        load(odd,"codes/c"+id+".cert.gz.bin",count);
        load(sem,"scodes/s"+id+".bin",count);
    }
    order(odd); order(sem);
    FILE* out=fopen("matched.bin","wb");
    require(out,"output");
    for(size_t i=0;i<odd.size();i++){
        require(odd[i].key==sem[i].key,"mismatch");
        uint64_t record[]={odd[i].key,odd[i].cost,sem[i].cost};
        require(fwrite(record,sizeof record,1,out)==1,"write");
    }
    require(fclose(out)==0,"close");
    printf("25 distinct and matched %zu\n",odd.size());
}
