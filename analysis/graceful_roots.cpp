// Independent fresh attempts from each root in both deterministic orders.
// No carryover or randomized fallback. Input: one decimal canonical key per line.
#define GRACEFUL_ROOT_PROBE
#include "graceful25.cpp"
#include <iostream>
int main(){
    U key;
    std::cout<<"key,root,order,solved,calls\n";
    while(std::cin>>key){
        for(int r=0;r<N;r++) for(int mode=0;mode<=1;mode++){
            Search g(key);
            g.reroot(r);
            Record rec{};
            bool ok=mode?g.attempt<1>(r,4096,rec):g.attempt<0>(r,4096,rec);
            if(ok){
                Mask diff=0,used=0;
                for(int v=0;v<N;v++){
                    used|=1u<<rec.label[v];
                    if(v!=r) diff|=1u<<std::abs(rec.label[v]-rec.label[g.parent[v]]);
                }
                if(used!=0x1ffffff || diff!=0x1fffffe || rec.label[r])return 1;
            }
            std::cout<<key<<","<<r<<","<<mode<<","<<ok<<","<<rec.nodes<<"\n";
        }
    }
}
