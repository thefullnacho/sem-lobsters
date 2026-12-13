"""Greedy shortlists. Use only the training split to choose candidates."""
import numpy as np

r=np.fromfile('train.scan',dtype=[('features','u1',(25,12)),('calls','<i2',(25,2))])
calls=r['calls'].reshape(-1,50).astype(np.int32)
with open("schedule.h","w") as out:
    print("constexpr int schedules[][12]={",file=out)
    for cap in [48,64,96,128,192,256,512]:
        # Estimate decoding a new root as 20 calls. Use hit rate per unit work.
        active=np.ones(len(calls),bool)
        picks=[]
        for _ in range(12):
            a=calls[active]
            cost=np.minimum(abs(a),cap).sum(0)
            cost[2:]+=20*len(a)
            rate=((a>0)&(a<=cap)).sum(0)/np.maximum(cost,1)
            rate[picks]=-1
            i=rate.argmax()
            picks.append(int(i))
            active &= (calls[:,i]<0)|(calls[:,i]>cap)
        print(cap,picks,int(active.sum()))
        print("{"+",".join(map(str,picks))+"},",file=out)
    print("};",file=out)
