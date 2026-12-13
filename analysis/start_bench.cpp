// Include directory must contain generated start_scores.h and schedule.h.
#define START_RULES
#include "start_scan.cpp"
#include "start_scores.h"
#include "schedule.h"
#include <climits>
constexpr unsigned caps[]={48,64,96,128,192,256,512};

int learned(const Search& tree,bool quick){
    Features features[N];
    describe(tree,features);
    int best=INT_MAX,choice=-1;
    for(int i=0;i<N;i++){
        const auto &x=features[i];
        int a=quick?quick0(x,i):calls0(x,i);
        int b=quick?quick1(x,i):calls1(x,i);
        if(a<best){best=a;choice=2*i;}
        if(b<best){best=b;choice=2*i+1;}
    }
    return choice;
}

Record run(U key,int mode){
    Search tree(key);
    Record r{};
    r.key=key;
    bool ok=false;
    if(mode>=5){
        int group=mode-5;
        for(int choice:schedules[group]){
            int root=choice/2;
            if(root) tree.reroot(root);
            else tree=Search(key);
            ok=choice%2?tree.attempt<1>(root,caps[group],r):tree.attempt<0>(root,caps[group],r);
            if(ok)break;
        }
    }else if(mode!=0){
        int choice=mode==1?48:mode==2?46:learned(tree,mode==4);
        if(choice/2) tree.reroot(choice/2);
        ok=choice%2?tree.attempt<1>(choice/2,4096,r):tree.attempt<0>(choice/2,4096,r);
    }
    if(ok)r.stage=1;
    if(!ok){
        if(mode!=0)tree=Search(key);
        ok=tree.attempt<1>(0,4096,r);
        if(ok)r.stage=mode==0?1:2;
    }
    for(int j=0;!ok && j<25;j++){
        int root=(j*7+1)%25;
        tree.reroot(root);
        ok=tree.attempt<0>(root,8192,r);
        if(ok)r.stage=3;
    }
    for(int j=0;!ok && j<256;j++){
        int root=tree.random()%25;
        tree.reroot(root);
        ok=tree.attempt<2>(root,32768,r);
        if(ok)r.stage=4;
    }
    return r;
}

void verify(const Record &r){
    Mask labels=0,diff=0;
    int path[25],n=0,h=0;
    if(!r.stage || r.root>=25 || r.label[r.root])std::abort();
    for(int i=49;i>=0;i--){
        if(r.key>>i&1){
            int x=r.label[n++];
            if(x>24)std::abort();
            labels|=1u<<x;
            if(h)diff|=1u<<std::abs(path[h-1]-x);
            path[h++]=x;
        }else --h;
    }
    if(n!=25 || h || labels!=0x1ffffff || diff!=0x1fffffe)std::abort();
}

int main(int argc,char**argv){
    std::vector<int> modes;
    for(int j=1;j<argc;j++){
        int m=std::atoi(argv[j]);
        if(m<0 || m>11)return 2;
        modes.push_back(m);
    }
    if(modes.empty())return 2;
    std::vector<U> keys;
    U key;
    while(fread(&key,sizeof key,1,stdin)==1)keys.push_back(key);
    if(ferror(stdin)||keys.empty())return 2;
    constexpr int B=500;
    puts("repeat,block,mode,rows,first,plan,calls,attempts,cpu_ns");
    for(int rep=0;rep<5;rep++){
        #pragma omp parallel for schedule(dynamic,1)
        for(int off=0;off<int(keys.size());off+=B){
            Record results[B];
            int count=std::min(B,int(keys.size())-off);
            for(unsigned step=0;step<modes.size();step++){
                int m=modes[(step+off/B+rep)%modes.size()];
                U start=now();
                for(int j=0;j<count;j++)results[j]=run(keys[off+j],m);
                U elapsed=now()-start;
                int first=0,plan=0;
                U nodes=0,tries=0;
                for(int j=0;j<count;j++){
                    const auto &r=results[j];
                    verify(r);
                    first+=r.attempts==1;plan+=r.stage==1;
                    nodes+=r.nodes; tries+=r.attempts;
                }
                printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu\n",rep,off/B,m,count,first,plan,
                    (unsigned long long)nodes,(unsigned long long)tries,(unsigned long long)elapsed);
            }
        }
    }
}
