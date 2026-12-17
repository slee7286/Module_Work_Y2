"""Independently authored checks; never imports or executes supplied teaching code.
Stdlib only (plus fitz for independently drawn objective plot).
Dataset uses Python Random(0), NOT NumPy default_rng(0); numerical results are supplementary.
"""
from pathlib import Path
import math, random, time, json
ROOT=Path(__file__).resolve().parent
checks=[]
def test(name, condition, detail=None):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
    assert condition, name

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def mv(A,x): return [dot(row,x) for row in A]
def solve(A,b):
    a=[list(row)+[v] for row,v in zip(A,b)]; n=len(b)
    for k in range(n):
        pivot=max(range(k,n),key=lambda i:abs(a[i][k]))
        if abs(a[pivot][k])<1e-12: raise ValueError('rank deficient')
        a[k],a[pivot]=a[pivot],a[k]
        for i in range(k+1,n):
            c=a[i][k]/a[k][k]
            for j in range(k,n+1): a[i][j]-=c*a[k][j]
    x=[0.]*n
    for i in range(n-1,-1,-1): x[i]=(a[i][-1]-dot(a[i][i+1:n],x[i+1:]))/a[i][i]
    return x

test('P1 two steps from 3', abs((.9*(.9*3+.2)+.2)-2.81)<1e-12)
test('P1 two steps from 1', abs((.9*(.9*1+.2)+.2)-1.19)<1e-12)
x=3.
for _ in range(10000): x-=.01*(x-2)
test('P1 10000 independent scalar updates', abs(x-2)<1e-12, x)
test('P1 minimum objective', .5*(x-2)**2+3==3.)
rng=random.Random(7)
for i in range(100):
    a,b=rng.uniform(-8,8),rng.uniform(-8,8); l=rng.random()
    gap=l*a*a+(1-l)*b*b-(l*a+(1-l)*b)**2
    test('square Jensen identity %d'%i, abs(gap-l*(1-l)*(a-b)**2)<1e-12)
    v=[rng.uniform(-2,2) for _ in range(6)]; p,q=1.2,3.1
    norm=lambda s:sum(abs(t)**s for t in v)**(1/s)
    test('norm ordering sample %d'%i,norm(q)<=norm(p)+1e-12)
test('official Young line has counterexample', 1 > .5*.5**2+.5*.5**2, {'lambda':.5,'z1':1,'z2':1,'lhs':1,'claimed_upper_bound':.25})
test('norm example', abs(math.hypot(1/math.sqrt(2),1/math.sqrt(2))-1)<1e-12 and math.sqrt(2)>1)
results=[]; histories=[]
for n,p in [(50,5),(100,5),(50,20),(200,50)]:
    rng=random.Random(0)
    X=[[rng.random() for j in range(p)] for i in range(n)]
    truth=list(range(1,p+1)); Y=[dot(row,truth)+rng.gauss(0,1) for row in X]
    G=[[sum(row[j]*row[k] for row in X) for k in range(p)] for j in range(p)]
    c=[sum(row[j]*y for row,y in zip(X,Y)) for j in range(p)]
    target=solve(G,c); H=[[2*v/p for v in row] for row in G]
    grad=lambda b:[2*(v-u)/p for v,u in zip(mv(G,b),c)]
    objective=lambda b:sum((y-dot(row,b))**2 for row,y in zip(X,Y))/p
    distance=lambda b:math.sqrt(sum((a-z)**2 for a,z in zip(b,target)))
    b=[0.]*p; history=[objective(b)]; start=time.perf_counter(); it=0
    while distance(b)>0.01 and it<10000:
        b=[a-.01*g for a,g in zip(b,grad(b))];history.append(objective(b));it+=1
    gd_time=time.perf_counter()-start
    start=time.perf_counter(); delta=solve(H,grad([0.]*p)); newton=[-v for v in delta]; nt=time.perf_counter()-start
    test('OLS GD tolerance n%d p%d'%(n,p),distance(b)<=.01, distance(b))
    test('OLS Newton one solve n%d p%d'%(n,p),distance(newton)<1e-9, distance(newton))
    test('OLS monotone n%d p%d'%(n,p),all(a>=z-1e-8 for a,z in zip(history,history[1:])))
    test('OLS normal residual n%d p%d'%(n,p),max(abs(z) for z in grad(target))<1e-8)
    # Independently check analytic gradient by central differences.
    candidate=[.1*(j+1) for j in range(p)]; eps=1e-4
    numeric=[]
    for j in range(p):
        lo=candidate.copy();hi=candidate.copy();lo[j]-=eps;hi[j]+=eps
        numeric.append((objective(hi)-objective(lo))/(2*eps))
    test('OLS finite-difference gradient n%d p%d'%(n,p),max(abs(a-b) for a,b in zip(numeric,grad(candidate)))<1e-5)
    record=dict(n=n,p=p,gd_iterations=it,newton_iterations=1,gd_seconds=gd_time,newton_seconds=nt,gd_error=distance(b),newton_error=distance(newton),estimate_to_generating_beta=math.sqrt(sum((a-b)**2 for a,b in zip(target,truth))),objective_final=objective(newton))
    results.append(record);histories.append(history)
# Independent figure, not a crop and not an execution of the supplied implementation.
import fitz
figdir=ROOT/'figures';figdir.mkdir(exist_ok=True)
doc=fitz.open();page=doc.new_page(width=560,height=300)
page.insert_text((25,20),'Independent OLS check: objective / p (Python Random(0))',fontsize=11)
h=histories[0];y0=min(h);y1=max(h); left,right,top,bottom=55,525,45,255
page.draw_line((left,top),(left,bottom));page.draw_line((left,bottom),(right,bottom))
points=[fitz.Point(left+i/(len(h)-1)*(right-left),bottom-(v-y0)/(y1-y0)*(bottom-top)) for i,v in enumerate(h)]
page.draw_polyline(points,color=(.1,.25,.7),width=1)
page.insert_text((240,285),'GD iterations',fontsize=10)
page.insert_text((left,273),'0',fontsize=9);page.insert_text((right-25,273),str(len(h)-1),fontsize=9)
page.insert_text((5,top+5),'%.1f'%y1,fontsize=9);page.insert_text((5,bottom),'%.2f'%y0,fontsize=9)
page.draw_circle((left+(right-left)/(len(h)-1),bottom),3,color=(.8,.2,.1),fill=(.8,.2,.1))
page.insert_text((260,65),'Blue: GD; red: one Newton update',fontsize=9)
doc.save(figdir/'independent-ols.pdf');doc.close()
report={'status':'passed','supplied_code_executed':False,'dataset':'stdlib random.Random(0), independently generated; not NumPy-seed-equivalent','checks':checks,'check_count':len(checks),'results':results,'scalar_final':x}
(ROOT/'independent-checks.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:report[k] for k in ['status','check_count','results','scalar_final']},indent=2))
