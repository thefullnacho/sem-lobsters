// Emit each free tree once by its centroid(s). Little-endian preorder keys for alpha_edge.
#include <cstdint>
#include <cstdlib>
#include <cstdio>
#include <vector>
using Key=uint64_t;
std::vector<Key> rooted[13];
long long emitted=0;
void emit(Key code) {
    if (std::fwrite(&code,sizeof code,1,stdout)!=1) std::exit(2);
    ++emitted;
}
// Append a nondecreasing multiset of rooted branches whose sizes sum to remaining.
void grow(int remaining,int limit,int smallest,size_t first,Key prefix,int target) {
    if (!remaining) {
        if (target) rooted[target].push_back(prefix<<1);
        else emit(prefix<<1);
        return;
    }
    for (int size=smallest;size<=limit && size<=remaining;++size) {
        if (remaining>size && remaining-size<size) continue;
        for (size_t i=size==smallest?first:0;i<rooted[size].size();++i)
            grow(remaining-size,limit,size,i,(prefix<<(2*size))|rooted[size][i],target);
    }
}
int main(int argc,char** argv) {
    int n=argc==2?std::atoi(argv[1]):0;
    if(n<3 || n>24) return 1;
    for(int s=1;s<=n/2;++s) grow(s-1,s-1,1,0,1,s);
    // Unique centroid: every branch is strictly smaller than half the tree.
    grow(n-1,(n-1)/2,1,0,1,0);
    // Two centroids: join an unordered pair of rooted halves at their roots.
    if(n%2==0) {
        auto& halves=rooted[n/2];
        for(size_t i=0;i<halves.size();++i)
            for(size_t j=i;j<halves.size();++j)
                emit((((halves[i]>>1)<<n)|halves[j])<<1);
    }
    std::fprintf(stderr,"%d %lld trees\n",n,emitted);
    return std::fflush(stdout)!=0;
}
