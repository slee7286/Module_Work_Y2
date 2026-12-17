"""Independent checks for problems 1-3; use seeded.py next to each body for problem 4."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations, product
from math import exp, isclose
from statistics import median
import json
root=Path(__file__).resolve().parents[2]
def save(section,res):
 (root/section/'checks'/'math.json').write_text(json.dumps(res,indent=2,default=str)+'\n');print(section,res)
# A1: identity at fixed price, table and network count.
gaps=[F(x,10)-F(y,10) for x,y in zip([95,46,48,79,850],[91,32,39,45,58])]
assert gaps==[F(x,10) for x in [4,14,9,34,792]]
widths=[1]+8*[2]+[1];params=sum((p+1)*q for p,q in zip(widths,widths[1:]));assert params==49
# A2: split at EVERY pairwise equidistance, sort all observations separately,
# combine pieces, and integrate quadratic error by an exact 3-node Simpson rule.
X=[F(j,100) for j in [10,30,40,64,80,90]];Y=[2,4,3,5,7,6];indices=range(6)
cut=sorted({F(0),F(1)}|{(a+b)/2 for a,b in combinations(X,2)})
def pred(x,k,omit=None):
 order=sorted((abs(x-X[i]),i) for i in indices if i!=omit)
 return F(sum(Y[j] for _,j in order[:k]),k)
res: dict[str,dict]={'A1':dict(gaps=gaps,parameters=params)}
for k in [1,3]:
 pieces=[];risk=F(0)
 for l,r in zip(cut,cut[1:]):
    mid=(l+r)/2;c=pred(mid,k);assert pred(r,k)==c
    if pieces and pieces[-1][2]==c:pieces[-1][1]=r
    else:pieces.append([l,r,c])
    risk+=sum(w*(1+(4*x+2-c)**2) for w,x in [(1,l),(4,mid),(1,r)])*(r-l)/6
 train=[pred(x,k) for x in X];mse=sum((a-b)**2 for a,b in zip(train,Y))/6
 if k==1:assert risk==F(3382,1875) and mse==0 and [q[1]*100 for q in pieces]==[20,35,52,72,85,100]
 else:assert risk==F(5141,3750) and mse==F(2,3) and [q[1]*100 for q in pieces]==[37,55,65,100]
 res[f'A2_{k}NN']=dict(regions=pieces,test_error=risk,training_predictions=train,training_MSE=mse)
loo=[pred(X[i],1,i) for i in indices];errs=[(p-y)**2 for p,y in zip(loo,Y)]
assert loo==[4,3,4,7,6,7] and sum(errs)/6==2;res['A2_loo']=dict(held_out_predictions=loo,errors=errs,mean=sum(errs)/6)
# A3 and B2: vary the actual matrix entry, not the simplified prediction formula.
def net(W,x,act,y,ridge=0):
 for j,M in enumerate(W):
    stage=[sum(a*b for a,b in zip(row,x)) for row in M];x=[act(t) for t in stage] if j<2 else stage
 return x[0],(x[0]-y)**2+ridge*sum(u*u for M in W for row in M for u in row)
def finite(args,l):
 W=args[0];old=W[l][0][0];h=1e-5
 W[l][0][0]=old+h;right=net(*args)[1];W[l][0][0]=old-h;left=net(*args)[1];W[l][0][0]=old
 return (right-left)/(2*h)
def sigmoid(x):return 1/(1+exp(-x))
args=([[[1,1],[-1,-1]],[[5,5],[2,2]],[[1,2]]],[1,1],sigmoid,1.8)
s,t=sigmoid(2),sigmoid(5);p=s*(1-s);q=t*(1-t);D=2*(t+2*s-1.8)
expected=[D*t,D*q*s,D*p*(5*q+4*p)];fd=[finite(args,j) for j in [2,1,0]]
assert max(abs(v-w) for v,w in zip(expected,fd))<1e-8
assert [round(x,5) for x in net(*args)]==[2.75490,0.91184] and [round(x,5) for x in fd]==[1.89702,.01118,.09088]
res['A3']=dict(output_loss=net(*args),exact_gradient_321=expected,finite_difference_321=fd,rounded_table_gradient=[2,0,2*.09*4*.09],fallback=[2,0,0]);save('a',res)
# B1 illustrative quantile, scaled economics, no made-up empirical input.
# For a continuous distribution with CDF G, d E[L]/da = c_o G(a)-c_u (1-G(a)).
for co,cu in product(range(1,8),repeat=2):
 q=F(cu,cu+co);assert co*q-cu*(1-q)==0
res={'B1':dict(zero_slope='G(a) = cu/(cu+co) for continuous CDF at the optimum; underestimation more costly implies q>1/2')}
for penalty in [0,.1]:
 args=([[[1,1],[0,-2]],[[1,0],[0,-1]],[[1,2]]],[1,3],lambda t:max(0,t),5,penalty)
 fd=[finite(args,j) for j in (0,1)];output,loss=net(*args)
 assert output==4 and all(isclose(v,w,abs_tol=1e-8) for v,w in zip(fd,[-2+2*penalty,-8+2*penalty]))
 res[f'B2_lambda_{penalty}']=dict(output=output,objective=loss,finite_difference_12=fd)
# B3: separate direct L1 minimisation for each coordinate via medians, and enumeration over the 31 unlabelled partitions.
data=dict(zip('ABCDEF',[(0,0),(2,0),(0,2),(6,6),(8,6),(6,8)]))
def distance(a,b):return sum(abs(x-y) for x,y in zip(a,b))
def centre(ids):return tuple(median(t) for t in zip(*(data[q] for q in ids)))
def cluster_cost(ids):return sum(distance(data[i],centre(ids)) for i in ids)
centres=[(9,6),(5,5)];passes=[]
for j in range(3):
 distances=[[distance(value,q) for value in data.values()] for q in centres];pairs=list(zip(*distances));assert all(a!=b for a,b in pairs)
 groups=[''.join(key for key,values in zip(data,pairs) if values[i]==min(values)) for i in [0,1]]
 updated=[centre(g) for g in groups];passes.append(dict(centres=centres,distances=distances,assigned=groups,updated=updated,objective_after_assignment=sum(map(min,pairs)),objective_after_update=sum(cluster_cost(g) for g in groups)))
 assert (updated==centres)==(j==2);centres=updated
assert [p['assigned'] for p in passes]==[['E','ABCDF'],['DEF','ABC'],['DEF','ABC']]
assert [p['updated'] for p in passes]==[[(8,6),(2,2)],[(6,6),(0,0)],[(6,6),(0,0)]]
parts=[]
for flags in product((0,1),repeat=5):
 if not any(flags):continue
 U,V=[''.join(key for key,bit in zip(data,(0,)+flags) if bit==i) for i in [0,1]];parts.append((cluster_cost(U)+cluster_cost(V),U,V))
assert len(parts)==31 and min(parts)==(8,'ABC','DEF')
z=(104,194,309);f=lambda c:sum(abs(x-c) for x in z)
assert [f(c+1)-f(c) for c in (64,150,250,338)]==[-3,-1,1,3]
assert [192-0.4*f(c) for c in (64,*z,349)]==[26,74,110,64,16]
res['B3']=dict(passes=passes,minimum=min(parts),enumerated=len(parts),figure_slopes=[-3,-1,1,3]);save('b',res)
