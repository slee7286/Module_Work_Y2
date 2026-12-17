"""Independent checks authored here; the provided Python file is never executed."""
from fractions import Fraction as F
from pathlib import Path
import json
import math
import random
from statistics import NormalDist

ROOT=Path(__file__).resolve().parent
checks=[]
def check(name,condition,detail=None):
    checks.append({'name':name,'passed':bool(condition),'detail':detail})

joint={(1,0):F(1,10),(2,0):F(1,10),(3,0):F(2,10),
       (1,1):F(1,10),(2,1):F(3,10),(3,1):F(2,10)}
px={x:sum(joint[x,y] for y in (0,1)) for x in (1,2,3)}
py={y:sum(joint[x,y] for x in (1,2,3)) for y in (0,1)}
p={x:joint[x,1]/px[x] for x in px}
check('PS2 supplied joint distribution normalises',sum(joint.values())==1)
check('PS2 marginal X',(px[1],px[2],px[3])==(F(1,5),F(2,5),F(2,5)),str(px))
check('PS2 marginal Y',(py[0],py[1])==(F(2,5),F(3,5)),str(py))
check('PS2 conditional means',tuple(p.values())==(F(1,2),F(3,4),F(1,2)),str(p))
check('PS2 Law of Iterated Expectations',sum(px[x]*p[x] for x in px)==py[1]==F(3,5))
minimum=sum(px[x]*p[x]*(1-p[x]) for x in px)
check('Conditional mean minimal squared risk',minimum==F(9,40),str(minimum))
for shift in (F(-1),F(-1,5),F(0),F(1,5),F(1)):
    risk=sum(prob*(F(y)-p[x]-shift)**2 for (x,y),prob in joint.items())
    check('Squared-risk decomposition, shift '+str(shift),risk==minimum+shift**2,str(risk))
for posterior in (F(7,10),F(5001,10000)):
    check('0–1 Bayes decision for '+str(posterior),1-posterior<posterior)
a,b=F(1),F(10);posterior=F(7,10);threshold=b/(a+b)
check('Asymmetric credit-loss threshold',threshold==F(10,11))
check('Credit loss switches optimal decision to 0',(1-posterior)*b==3 and posterior*a==F(7,10))
check('At cost threshold either decision ties',(1-threshold)*b==threshold*a)
normal=NormalDist()
for u in (0.0001,0.01,0.25,0.5,0.75,0.99,0.9999):
    check('Normal inverse-transform round-trip '+str(u),math.isclose(normal.cdf(normal.inv_cdf(u)),u,abs_tol=1e-12))
# A continuous CDF can have flat intervals: half the mass is uniform on [-2,-1],
# the other half on [1,2]. F(0)=F(0.5)=1/2, so continuity is not strict increase.
def gap_cdf(x):
    if x<-2:return 0.
    if x<-1:return (x+2)/2
    if x<1:return .5
    if x<2:return .5+(x-1)/2
    return 1.
check('Continuity alone does not imply invertibility',gap_cdf(0)==gap_cdf(.5)==.5)

rng=random.Random(314159);n=5;sims=20000;experiments=[]
# Draw the sample mean directly from its exact N(mu, I_d/n) distribution.
# This is independent check code, not the supplied simulation script.
for d in (2,5):
    for mu in (0.,.75,3.):
        total_mean=total_js=0.
        for _ in range(sims):
            avg=[rng.gauss(mu,1/math.sqrt(n)) for _ in range(d)]
            normsq=sum(v*v for v in avg)
            factor=max(0.,1-(d-2)/(n*normsq)) if normsq else (1. if d==2 else 0.)
            loss_mean=sum((v-mu)**2 for v in avg)
            loss_js=sum((factor*v-mu)**2 for v in avg)
            total_mean+=loss_mean;total_js+=loss_js
        mean_risk=total_mean/sims;js_risk=total_js/sims
        experiments.append({'d':d,'n':n,'mu':mu,'replications':sims,'mean_total_mse':mean_risk,'positive_part_js_total_mse':js_risk,'exact_mean_total_mse':d/n})
        check(f'Normal-mean total risk d/n, d={d}, mu={mu}',abs(mean_risk-d/n)<.025,mean_risk)
        if d==2:check(f'd=2 identical estimators, mu={mu}',mean_risk==js_risk)
        else:check(f'd=5 shrinkage sanity check, mu={mu}',js_risk<mean_risk,{'mean':mean_risk,'JS':js_risk})
# Baseline loss variance differs from pooled estimator-coordinate variance.
supplied_proxy=math.sqrt(1/n)/math.sqrt(10000)
correct_loss_se=math.sqrt((2*5/n**2)/10000)
check('Estimator SD is not the Monte Carlo loss SD',not math.isclose(supplied_proxy,correct_loss_se),{'source_proxy_at_d5':supplied_proxy,'correct_mean_estimator_loss_se':correct_loss_se})
# Lecture examples, derived independently from the frozen slide data.
def knn(data,x,k):
    neighbours=sorted(data,key=lambda xy:(abs(xy[0]-x),xy[0]))[:k]
    return sum(F(y) for _,y in neighbours)/k
regression=[(1,0),(2,1),(3,4),(4,3),(5,2)]
check('Five-neighbour regression is constant',all(knn(regression,F(x,4),5)==2 for x in range(25)))
check('One-neighbour regression intervals',[knn(regression,F(x,4),1) for x in (5,9,13,17,21)]==list(map(F,(0,1,4,3,2))))
check('Two-neighbour regression intervals',[knn(regression,F(x,2),2) for x in (3,5,7,9)]==[F(1,2),F(5,2),F(7,2),F(5,2)])
cvdata=[(1,1),(2,0),(4,2),(7,5),(11,9)]
losses=[(F(y)-knn([z for j,z in enumerate(cvdata) if j!=i],F(x),1))**2 for i,(x,y) in enumerate(cvdata)]
check('Five-fold one-NN held-out squared errors',losses==list(map(F,(1,1,4,9,16))),list(map(str,losses)))
check('Five-fold one-NN mean squared error',sum(losses)/5==F(31,5),str(sum(losses)/5))
cut=F(1,5)
one_nn_test=cut**3/3+(1-cut)-(1-cut**3)/3
check('One-NN classification example exact test risk',one_nn_test==F(59,125),str(one_nn_test))
check('Three-NN lower test risk despite higher training error',F(1,3)<one_nn_test)
check('Cover–Hart sharper factor needs binary qualification',F(2,3)>2*F(2,3)*(1-F(2,3)))
# Exhaust all independent ±1 training noises for X rows (1,-1),(1,0),(1,1).
xs=(-1,0,1);betas=[];training=[];test=[];newpoint=[]
for mask in range(8):
    noise=[F(1) if mask&(1<<i) else F(-1) for i in range(3)]
    ys=[1+2*x+u for x,u in zip(xs,noise)]
    b0=sum(ys)/3;b1=sum(F(x)*y for x,y in zip(xs,ys))/2
    predictions=[b0+b1*x for x in xs];betas.append((b0,b1))
    training.append(sum((y-f)**2 for y,f in zip(ys,predictions))/3)
    test.append(1+sum((1+2*x-f)**2 for x,f in zip(xs,predictions))/3)
    newpoint.append(b0+2*b1)
check('OLS unbiased in fixed full-rank example',sum(b[0] for b in betas)/8==1 and sum(b[1] for b in betas)/8==2)
check('OLS conditional prediction variance',sum((v-5)**2 for v in newpoint)/8==F(7,3))
check('Expected training MSE in linear smoother example',sum(training)/8==F(1,3))
check('Expected fresh-label MSE at fixed design',sum(test)/8==F(5,3))
check('Optimism equals 2 sigma^2 p/n',sum(test)/8-sum(training)/8==F(4,3))

failures=[c for c in checks if not c['passed']]
report={'status':'passed' if not failures else 'failed','checks':checks,'check_count':len(checks),'failures':failures,
        'simulation_sanity_checks':experiments,'source_code_executed':False,
        'scope':'Finite numerical checks support the written derivations; they do not establish general estimator dominance.'}
(ROOT/'parent-mathematical-checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':report['status'],'check_count':len(checks),'failures':failures,'experiments':experiments},indent=2))
if failures:raise SystemExit(1)
