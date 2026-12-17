"""Independent checks for A4. No paper code, numerical libraries or supplied data are executed."""
from math import sqrt,log,fsum
from random import Random
from itertools import islice

def mt(seed):
    """Reconstruct the legacy single-seed MT19937 state in the standard library, not NumPy."""
    state=[seed]
    for j in range(1,624):
        prev=state[-1];state.append((1812433253*(prev^(prev>>30))+j)&0xffffffff)
    r=Random(0);r.setstate((3,tuple(state)+(624,),None));return r

def normals(r):
    """Polar transform; order of each pair matters for the reconstruction."""
    while True:
        a,b=2*r.random()-1,2*r.random()-1
        r2=a*a+b*b
        if 0<r2<1:
            c=sqrt(-2*log(r2)/r2);yield b*c;yield a*c
from pathlib import Path
import json
r=mt(0);xs=[[r.random() for j in range(20)] for _ in range(100)];eps=list(islice(normals(r),100));ys=[sum((3*row[0],2*row[1],e)) for row,e in zip(xs,eps)]
def dot(u,v):return fsum(a*b for a,b in zip(u,v))
def norm(v):return sqrt(dot(v,v))
def rss(v):return fsum((y-dot(t,v))**2 for t,y in zip(xs,ys))
# Two-pass modified Gram-Schmidt; project response, then backsolve in the triangular factor.
cols=list(zip(*xs));Q=[];R=[[0.]*20 for _ in cols]
for j,col in enumerate(cols):
    v=list(col)
    for _ in range(2):
        for k,q in enumerate(Q):
            h=dot(v,q);R[k][j]+=h;v=[z-h*e for z,e in zip(v,q)]
    R[j][j]=norm(v); Q.append([u/R[j][j] for u in v]);assert R[j][j]>1e-6
sol=[0.]*20
for j in reversed(range(20)):sol[j]=(dot(Q[j],ys)-dot(R[j],sol))/R[j][j]
gram=[[dot(c,d) for d in cols] for c in cols];rhs=[dot(c,ys) for c in cols]
assert max(abs(dot(g,sol)-y) for g,y in zip(gram,rhs))<1e-10
# Bound largest eigenvalue of the entrywise positive Gram matrix, via component ratios.
u=[1.]*20
for _ in range(24):
    w=[dot(g,u) for g in gram]; bounds=[v/z for z,v in zip(u,w)];u=[v/norm(w) for v in w]
assert max(bounds)+1<1000
# Independent affine recurrence on sufficient statistics, not on the printed arrays/functions.
# The penalised iteration is v_next=(I-.002G)v+.002h-.002a v. Track just until a hits 0;
# advance the remaining linear system by squaring, without replaying the loop.
B=[[(j==k)-.002*h for k,h in enumerate(row)] for j,row in enumerate(gram)]
v=[0.]*20;pen=1.;step=0
while pen>0:
    assert dot(v,v)>=1e-6 or norm([dot(g,v)+pen*z-t for g,z,t in zip(gram,v,rhs)])>=5e-7
    nxt=[dot(row,v)+.002*(q-pen*z) for row,q,z in zip(B,rhs,v)];pen-=dot(v,v)/1000;v=nxt;step+=1;assert step<10000
# Once projected, 0 is absorbing and ||v-sol|| contracts. This lower bound rules out early exit.
lower=norm(sol)-norm([a-b for a,b in zip(v,sol)]);assert lower>.001

def advance(n):
    delta=[a-b for a,b in zip(v,sol)];power=B
    while n:
        if n%2:delta=[dot(row,delta) for row in power]
        n//=2
        if n:power=[[dot(q,w) for w in power] for q in power] # symmetric
    return [a+b for a,b in zip(sol,delta)]
logged=advance(9901-step);end=advance(10000-step)
assert abs(rss(logged)-rss(sol))<1e-12 and max(abs(a-b) for a,b in zip(end,sol))<1e-10
res=dict(method='stdlib MT19937 state and polar normal pairs; QR least squares; sufficient statistics and matrix powers for projected iteration',seed=0,rows=100,p=20,rank=len(Q),max_eigenvalue_bounds=[min(bounds),max(bounds)],QR_estimate=sol,QR_RSS=rss(sol),expected_RSS=100-len(Q),first_zero_penalty_at_i=step-1,coefficient_norm_lower_bound_after_projection=lower,final_log_i=9900,final_logged_RSS=rss(logged),final_i=9999,final_a=0,final_b=end)
print(json.dumps(res));Path(__file__).with_suffix('.json').write_text(json.dumps(res,indent=2)+'\n')
