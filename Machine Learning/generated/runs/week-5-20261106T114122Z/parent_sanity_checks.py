"""Independent checks; never imports or executes supplied course code."""
from pathlib import Path
from fractions import Fraction as F
import math,json
R=Path(__file__).resolve().parent
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
for initial,expected in [(F(3),[F('2.9'),F('2.81')]),(F(1),[F('1.1'),F('1.19')])]:
    x=initial
    for step,target in enumerate(expected):
        x=x-F('.1')*(x-2)
        check(f'quadratic GD {initial} step {step+1}',x==target)
check('quadratic unique minimiser',F('.5')*(F(2)-2)**2+3==3)
check('long GD contraction',abs(.99**10000)<1e-40)
# Norm nesting: normalise by l_p, then every coordinate has absolute value <=1.
# For q>p, sum |z_j|^q <= sum |z_j|^p=1, hence ||x||_q<=||x||_p.
for p in [1,1.5,2,3,5]:
    for q in [p+1,p+3]:
        for x in [(1,2,3),(.2,-.5,.9),(0,0,0)]:
            lp=sum(abs(z)**p for z in x)**(1/p)
            lq=sum(abs(z)**q for z in x)**(1/q)
            check(f'norm nesting p={p} q={q} x={x}',lq<=lp+1e-12)
check('l2 inside l1 outside example',math.sqrt(2)*.6<1 and 2*.6>1)
# Subgradient optimality for general univariate half-MSE + lambda|b|.
for a in [.5,1,3]:
    for c in [-2,-.7,0,.7,2]:
        for lam in [0,.5,1]:
            b=math.copysign(max(abs(c)-lam,0),c)/a
            residual=a*b-c
            check(f'soft threshold a={a} c={c} lambda={lam}',abs(residual+lam*math.copysign(1,b))<1e-12 if b else abs(residual)<=lam+1e-12)
# Ridge rank-deficient X=[1,2], n=1: (XTX+lambda I)^-1 XTy = y*[1,2]/(5+lambda).
for lam in [F(1),F(2),F(10)]:
    y=F(3);b=[y/(5+lam),2*y/(5+lam)]
    check(f'ridge PD solve lambda={lam}',(1+lam)*b[0]+2*b[1]==y and 2*b[0]+(4+lam)*b[1]==2*y and (1+lam)*(4+lam)-4>0)
failed=[c for c in checks if not c['passed']]
report={'status':'passed' if not failed else 'failed','check_count':len(checks),'failures':failed,'checks':checks,'limits':['Finite sanity checks supplement derivations, not proofs of arbitrary theorems.']}
(R/'parent-mathematical-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='checks'}))
assert not failed
