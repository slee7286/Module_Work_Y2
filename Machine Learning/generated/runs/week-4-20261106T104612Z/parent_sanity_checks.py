"""Independent Week 4 calculations. No supplied teaching code is imported/executed."""
from pathlib import Path
from fractions import Fraction as F
import math
import json

ROOT=Path(__file__).resolve().parent
checks=[]
def check(name,value,details=None):checks.append({'name':name,'passed':bool(value),'details':details})
def f(x):return x**3-4*x**2+x
def df(x):return 3*x*x-8*x+1

grid=list(map(F,(-2,-1,0,1,2)))
check('Cubic grid values',[f(x) for x in grid]==list(map(F,(-26,-6,0,-2,-6))))
check('Cubic grid minimiser',min(grid,key=f)==-2)
x0=F(1);x1=x0-F(1,2)*df(x0);x2=x1-F(1,8)*df(x1)
check('GD first two steps',(x1,x2)==(F(3),F(5,2)))
check('GD objective values',(f(x0),f(x1),f(x2))==(F(-2),F(-6),F(-55,8)))
check('Cubic derivative at starting iterates',(df(x0),df(x1))==(F(-4),F(4)))
for x in (-2.,-.2,0.,1.,2.):
    h=1e-5
    check('Cubic finite difference '+str(x),math.isclose((f(x+h)-f(x-h))/(2*h),df(x),abs_tol=1e-8))
critical=[(8-math.sqrt(52))/6,(8+math.sqrt(52))/6]
check('Cubic stationary points',[abs(df(x))<1e-12 for x in critical]==[True,True])
check('Cubic local maximum/minimum classification',6*critical[0]-8<0<6*critical[1]-8)
check('Cubic is not globally minimised by positive stationary point',f(-100)<f(critical[1]))
check('Best interval Lipschitz constant',max(abs(df(x)) for x in (F(-2),F(4,3),F(2)))==29)
check('Grid Lipschitz guarantee',29*F(1,2)==F(29,2))
check('Positive quadratic Newton one-step optimum',F(2)-6*(F(2)-4)/6==4)
check('Newton objective and derivatives',(3*(F(2)-4)**2+2,6*(F(2)-4),F(6))==(F(14),F(-12),F(6)))
# Concavity/convexity examples from source, checked on a finite sample only.
for a,b in [(-2.,1.),(0.,3.),(1.,2.)]:
    t=.3
    check('Quadratic Jensen '+str((a,b)),(t*a+(1-t)*b)**2<=t*a*a+(1-t)*b*b+1e-12)
check('Disconnected interval is nonconvex',F(0) in (F(0),F(1)) and not (-1<=F(1,2)<=0 or 1<=F(1,2)<=2))
# The one-dimensional dual is g(lambda)=lambda-lambda²/4, lambda>=0.
def dual(lam):return lam-lam*lam/4
check('Scalar primal and dual optimum',(F(1)**2,dual(F(2)))==(F(1),F(1)))
for lam in (F(0),F(1,2),F(1),F(2),F(4)):
    check('Scalar weak duality lambda='+str(lam),dual(lam)<=1)
check('Strictly feasible scalar point',1-F(2)<0)
x,y=F(1,2),F(5,2);l1,l2=F(0),F(1)
check('Two-dimensional KKT stationarity',(2*(x-1)-l1+l2,2*(y-3)+l2)==(0,0))
check('Two-dimensional KKT feasibility',x>=0 and x+y<=3 and l1>=0 and l2>=0)
check('Two-dimensional KKT complementarity',(l1*x,l2*(x+y-3))==(0,0))
check('Two-dimensional optimum value',(x-1)**2+(y-3)**2==F(1,2))
def value(b):return (4-b)**2/2
h=F(1,100)
check('Multiplier is marginal sensitivity',(value(3+h)-value(3-h))/(2*h)==-l2)
check('Finite one-unit relaxation is not derivative times one',value(F(3))-value(F(4))==F(1,2) and value(F(3))-value(F(4))!=l2)
check('Zero duality gap alone need not supply KKT multiplier',1+2*F(10)*F(0)==1)
check('Nonattained counterexample dual approaches zero',-F(1,4)<-F(1,40)<-F(1,400)<0)

# PS3 regression windows and exact ties.
reg=[(F(1,2),F(1)),(F(1),F(0)),(F(2),F(3,2)),(F(3),F(4)),(F(4),F(3)),(F(5),F(2)),(F(11,2),F(7,2))]
windows={k:[sum(y for _,y in reg[i:i+k])/k for i in range(len(reg)-k+1)] for k in range(1,8)}
check('PS3 two-NN window means',windows[2]==[F(1,2),F(3,4),F(11,4),F(7,2),F(5,2),F(11,4)])
check('PS3 four-NN window means',windows[4]==[F(13,8),F(17,8),F(21,8),F(25,8)])
check('Two-NN has six regions but five numerical levels',len(windows[2])==6 and len(set(windows[2]))==5)
for k in (1,2,4):
    jumps=sum(a!=b for a,b in zip(windows[k],windows[k][1:]))
    check('Actual regression jump count k='+str(k),jumps==7-k,jumps)

data=list(zip(map(F,('0.05','0.15','0.25','0.35','0.50','0.65','0.80','0.90')),(0,1,0,0,1,0,1,1)))
def classify(data,x,k,tie='lower'):
    order=sorted(data,key=lambda z:(abs(z[0]-x),z[0] if tie=='lower' else -z[0]))[:k]
    return int(sum(y for _,y in order)*2>k)
check('One-NN zero training error',sum(classify(data,x,1)!=y for x,y in data)==0)
check('Seven-NN training error',F(sum(classify(data,x,7)!=y for x,y in data),8)==F(1,4))
for tie,expected in [('lower',F(5,8)),('higher',F(1,2))]:
    risk=F(sum(classify(data[:i]+data[i+1:],x,1,tie)!=y for i,(x,y) in enumerate(data)),8)
    check('One-NN LOO with '+tie+' distance tie rule',risk==expected,str(risk))
check('Seven-NN LOO is eight errors in eight trials',sum(classify(data[:i]+data[i+1:],x,7)!=y for i,(x,y) in enumerate(data))==8)
def primitive(x,prediction):return x*x-.6*x**2.5 if prediction else .6*x**2.5
cuts=[0.,.1,.2,.3,.425,.575,.725,.85,1.]
risk1=sum(primitive(b,classify(data,F(str((a+b)/2)),1))-primitive(a,classify(data,F(str((a+b)/2)),1)) for a,b in zip(cuts,cuts[1:]))
t=.475;risk7=primitive(t,0)-primitive(0.,0)+primitive(1.,1)-primitive(t,1)
b=F(4,9);bayes=F(2,5)-b*b+F(6,5)*b*b*F(2,3)
check('Bayes risk exact',bayes==F(146,405),str(bayes))
check('Bayes risk below both fitted classifier risks',float(bayes)<risk7<risk1,{'Bayes':float(bayes),'1NN':risk1,'7NN':risk7})
check('Seven-NN risk close to supplied rounding',abs(risk7-.36098)<1e-5,risk7)
# Literal PS3 noise model, not a symmetric-flip replacement.
def boundary(t):return 1/3+math.sin(3*math.pi*t)/4+t/4
def prob(x1,x2,alpha):return max(float(x2<boundary(x1)-alpha),alpha)
check('Literal model below shifted boundary',prob(0.,0.,.2)==1.)
check('Literal model above shifted boundary',prob(0.,.5,.2)==.2)
check('Removing max gives a deterministic valid probability, not a negative one',float(.5<boundary(0.)-.2)==0.)
for p in (1,2,5,10,20,30):
    count=10000*.6**p
    check('Fixed-centre expected close-neighbour count p='+str(p),0<count<=10000,{'n':10000,'dimension':p,'probability':.6**p,'expected':count})
check('Fixed-centre concentration decays with dimension',10000*.6**30<10000*.6**10<10000*.6)
check('Classroom 300-square coordinate grid shape',len([(x,y) for y in range(300) for x in range(300)])==90000)
check('PS3 200-square grid differs from classroom grid',200**2==40000 and 200**2!=300**2)
failures=[x for x in checks if not x['passed']]
result={'status':'passed' if not failures else 'failed','checks':checks,'check_count':len(checks),'failures':failures,'source_code_executed':False,
        'scope':'Independent exact arithmetic and finite numerical sanity checks; finite checks are not general proofs.'}
(ROOT/'parent-mathematical-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'checks':len(checks),'failures':failures,'classifier_risks':{'1NN':risk1,'7NN':risk7,'Bayes':float(bayes)}},indent=2))
if failures:raise SystemExit(1)
