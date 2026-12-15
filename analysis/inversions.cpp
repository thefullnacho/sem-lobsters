// Deterministic restarts of the gracious witness search. No claim of completeness.
#define GRACIOUS_LIBRARY
#include "gracious.cpp"
#include <array>

int main(int argc,char**argv){
    if(argc!=3)return 2;
    int n=std::atoi(argv[1]), tries=std::atoi(argv[2]);
    if(n<3||n>MAX||tries<1)return 2;
    Key k;
    while(std::fread(&k,8,1,stdin)){
        Search s(k,n);
        int best=n*n;
        std::array<int,MAX> saved{};
        for(int j=0;j<tries && best>1;++j){
            int r=j%n;
            s.mode=2;
            s.root(r);
            s.low=s.side[r];
            s.lab[r]=0;
            s.left=384;
            if(!s.dfs(n-1,s.child[r],(1u<<n)-2))continue;
            int inv=0,count=0;
            for(int v=0;v<n;++v)
                if(s.side[v]==s.low)inv+=s.lab[v]-count++;
            if(inv<best){
                best=inv;
                std::copy_n(s.lab,n,saved.begin());
            }
        }
        if(best<n*n){
            std::printf("%llu %d",k,best);
            for(int v=0;v<n;++v)std::printf(" %d",saved[v]);
            puts("");
        }
    }
    return ferror(stdin)||fflush(stdout);
}
