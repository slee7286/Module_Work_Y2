"""Independent spot checks on numerical claims, not a certificate of every proof."""
import math,json,itertools
from pathlib import Path
from fractions import Fraction as F
r=Path(__file__).resolve().parent
out={}
def record(label,value):out[label]=value
v=math.log(1.25)/math.log(1.1);assert abs(v-2.341235)<1e-6
record('PS2 wheat, ratio then exact',[.25/.1,v]);record('PS2 vouchers: supply and demand, exact',[math.log(1.1)/math.log(1.02),-math.log(1.1)/math.log(.918)])
X=range(1,12);gain=lambda i,j:sum(1 if abs(k-i)<abs(k-j) else .5 if abs(k-i)==abs(k-j) else 0 for k in X)
br={j:[i for i in X if gain(i,j)==max(gain(a,j) for a in X)] for j in X};assert all(v==[j+1 if j<6 else j-1 if j>6 else 6] for j,v in br.items());eq=[(i,j) for i in X for j in X if i in br[j] and j in br[i]];assert eq==[(6,6)];dist={(i,j):sum(min(abs(k-i),abs(k-j)) for k in X) for i in X for j in X};best=sorted(x for x,y in dist.items() if y==min(dist.values()) and x[0]<=x[1]);assert best==[(3,8),(3,9),(4,9)] and dist[6,6]==30 and dist[best[0]]==15;record('PS2 location, 121 feasible pairs',[br,eq,best])
for grade,want in [(85,[(0,1),(1,0)]),(50,[(1,1)])]:
    payoff=lambda a,b:([20,grade,100][a+b]-20*a);actions=[0,1];eq=[(a,b) for a,b in itertools.product(actions,repeat=2) if payoff(a,b)>=payoff(1-a,b) and payoff(b,a)>=payoff(1-b,a)];assert eq==want;record(f'PS2 effort at {grade} (1=work)',eq)
# Rail capacity: search all non-negative integer ticket allocations; KKT confirms tangency / zero sales corner.
for mode,g,s,target in [('offpeak',280,240,(140,120)),('peak',680,200,(280,0))]:
    rev=lambda x,y:x*(g-x)/2+y*(s-y)/4
    ans=max((rev(a,b),a,b) for a in range(281) for b in range(281-a));assert ans[1:]==target;record('Jan 2025 B1 '+mode+' revenue and quantities',ans)
assert (680-2*280)/2==60>200/4
# Jan 2025 Q3: fourth-root utility, implemented e=2. v_bad=0, v_good=4; e=0 gives utility one with wage 1.
e0=(F(10000,4)+F(300,4))-1; e2=(F(30000,4)+F(100,4));assert e2-3**4==7444 and e2-F(3,4)*4**4==7333 and e0==2574
record('Jan 2025 B3 principal payoff low, high observable, high hidden',[int(e0),int(e2-81),int(e2-192)])
assert F(100*25,50**2)==1 and (50-10)*80//2==1600 and 50-(20+20)/2==30
record('Advertising, fee and symmetric Cournot price',[25,1600,30]);assert F(20-10,20-5)==F(2,3)
# 2026 B3: public L announced before choice. On not-L choose a with prob(high|a)=1, prob(high|b)=1/4.
prior=F(4,5)*25+F(1,5)*4;low=F(1,5)*25+F(4,5)*4;fb=prior-1;sb=prior-F(4,5)*F(5,3)**2;device=F(4,5)*(25-F(4,3)**2)+F(1,5)*4
assert fb==F(99,5) and sb==F(836,45) and device-sb==F(4,5) and sb>low
record('Jan 2026 B3 low, observable, hidden, signal, value',[str(i) for i in [low,fb,sb,device,device-sb]])
(r/'numerical-checks.json').write_text(json.dumps(out,indent=2));print(len(out),'groups of numerical checks');print(list(out.items())[-5:])
