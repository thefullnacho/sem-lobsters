"""Fit only on train.scan. Emit small C++ decision tables for timing."""
import numpy as np
from sklearn.tree import DecisionTreeRegressor,export_text

schema=np.dtype([('features','u1',(25,12)),('calls','<i2',(25,2))])
names="degree leaves depth balance shortest branches max_neighbor twin size below left_degree right_degree index".split()

def matrix(rows):
    x=rows['features']
    return np.column_stack((x.reshape(-1,12),np.tile(np.arange(25,dtype=np.uint8),len(x))))

def report(name,rows,choices):
    calls=rows['calls'].reshape(-1,50)
    cost=calls[np.arange(len(rows)),choices]
    print(name, 'mean calls',round(np.abs(cost).mean(),2),'solved',int(sum(cost>0)),
          'within 64',int(sum((cost>0)&(cost<=64))),'median',np.median(abs(cost)))

train=np.fromfile('train.scan',dtype=schema)
val=np.fromfile('validation.scan',dtype=schema)
x=matrix(train)
v=matrix(val)
for root,label in [(0,'center'),(24,'last')]:
    for order in (0,1):report(label+str(order),val,root*2+order)
report('best observed',val,np.where(val['calls']>0,val['calls'],5000).reshape(-1,50).argmin(1))
with open('start_scores.h','w') as out:
    for target in ('calls','quick'):
        pred=[]
        for order in (0,1):
            y=train['calls'][:,:,order].flatten()
            y=np.where(y>0,y,5000) if target=='calls' else ((y<0)|(y>96)).astype(int)
            model=DecisionTreeRegressor(max_depth=6,min_samples_leaf=2500,random_state=1)
            model.fit(x,y)
            pred.append(model.predict(v))
            print(target,order,export_text(model,feature_names=names,max_depth=2))
            tree=model.tree_
            def emit(k):
                f=tree.feature[k]
                if f<0:return str(round(tree.value[k,0,0]*100000))
                lhs=names[f] if f==12 else "x."+names[f]
                return f"({lhs}<={int(tree.threshold[k])}?{emit(tree.children_left[k])}:{emit(tree.children_right[k])})"
            print(f"inline int {target}{order}(const Features& x,int index){{(void)index;return {emit(0)};}}",file=out)
        selected=np.array(pred).T.round(5).reshape(-1,50).argmin(1)
        report(target,val,selected)
        print('frequent start indices',np.bincount(selected,minlength=50))
