#!/usr/bin/env python3
"""Independent stdlib-only finite sanity checks; not theorem proofs or PDF layout checks."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import hashlib,json,math,random,re,sys
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'lecture'
checks=[]
def check(name,condition,detail=None):
 checks.append(dict(name=name,passed=bool(condition),detail=detail))
def mean(x): return sum(x,Q(0))/len(x)
c=json.loads((OUT/'coverage.json').read_text())
body=(OUT/'body.tex').read_text()
manifest={x['path']:x for x in json.loads((ROOT/'source-manifest.json').read_text()) if x['component']=='lecture'}
for path,item in manifest.items():
 b=(ROOT/'snapshot'/path).read_bytes()
 check('frozen source SHA256: '+path,hashlib.sha256(b).hexdigest()==item['sha256'])
 if 'lines' in item: check('original transcript line count: '+path,len(b.decode().splitlines())==item['lines'])
for fn,n in [('lecture2b.pdf',85),('lecture2b_sol.pdf',88)]:
 entries=[x for x in c['slides'] if x['source'].endswith('/'+fn)]
 check('all physical pages separately accounted: '+fn,sorted(x['page'] for x in entries)==list(range(1,n+1)),len(entries))
 check('all slide mappings resolve: '+fn,all(('\\label{'+x['section']+'}') in body for x in entries))
for t in c['transcripts']:
 lines=[i for r in t['ranges'] for i in range(r['start'],r['end']+1)]
 check('non-overlapping exhaustive transcript ranges: '+t['source'],lines==list(range(1,t['total_lines']+1)),dict(lines=len(lines),ranges=len(t['ranges'])))
 check('transcript mapping labels resolve: '+t['source'],all(r['section'] is None or '\\label{'+r['section']+'}' in body for r in t['ranges']))
# Parse actual body citations, including page ranges and multiple transcript line ranges.
cites=re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}\{([^}]+)\}',body)
check('substantive citations exist',len(cites)>=30,len(cites))
for path,loc in cites:
 ok=path in manifest
 nums=[]
 if ok:
  n=manifest[path].get('pages',manifest[path].get('lines'))
  # Description trailing figure reference is ignored after semicolon.
  core=loc if 'transcript lines' in loc else loc.split(';')[0]
  for a,b in re.findall(r'(\d+)(?:--(\d+))?',core):
   nums.extend(range(int(a),int(b or a)+1))
  ok=bool(nums) and all(1<=v<=n for v in nums)
 check('citation target: '+path+' '+loc,ok)
for fig in c['figures']:
 p=ROOT/fig['asset']
 check('artwork asset and hash: '+fig['asset'],p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==fig['sha256'])
 check('artwork original-page target: '+fig['asset'],fig['source'] in manifest and 1<=fig['page']<=manifest[fig['source']]['pages'])
refs=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)
check('all referenced artwork exists',all((ROOT/p).is_file() for p in refs),len(refs))
check('figure ledger exactly matches body artwork',set(refs)=={x['asset'] for x in c['figures']})
check('fragment boundary and no document wrapper',body.startswith('\\subsection') and not re.search(r'\\(?:documentclass|begin\{document\}|section\{)',body))
# Ignore comments and escaped braces when checking syntax balance.
s=re.sub(r'(?<!\\)%[^\n]*','',body)
s=re.sub(r'\\[{}]','',s)
depth=0;balanced=True
for ch in s:
 if ch=='{':depth+=1
 elif ch=='}':
  depth-=1
  if depth<0:balanced=False
check('balanced TeX braces',balanced and depth==0,depth)
stack=[];env_ok=True
for kind,env in re.findall(r'\\(begin|end)\{([^}]+)\}',s):
 if kind=='begin':stack.append(env)
 elif not stack or stack.pop()!=env:env_ok=False
check('nested TeX environments',env_ok and not stack)
check('no placeholders or unwanted name',not any(x in body.lower() for x in ['[unrendered','todo','tower property','[skill_pruned]']))
check('all four exercise question-answer pairs',all(t in body for t in ['Exercise: nearest-neighbour regression curves','Exercise: training versus test error','Exercise: five-fold error of 1-NN','Exercise: OLS bias and prediction variance']))
check('non-examinable appendix distinct','Optional appendix: non-examinable theory' in body)
# 1-NN/2-NN/5-NN: calculate neighbours directly, compare with native interval answers.
data=[(Q(1),Q(0)),(Q(2),Q(1)),(Q(3),Q(4)),(Q(4),Q(3)),(Q(5),Q(2))]
def knn(x,k,pts):return mean([p[1] for p in sorted(pts,key=lambda p:abs(p[0]-x))[:k]])
def stated(x,k):
 if k==5:return Q(2)
 if k==1:return [Q(0),Q(1),Q(4),Q(3),Q(2)][sum(x>Q(t,2) for t in [3,5,7,9])]
 return [Q(1,2),Q(5,2),Q(7,2),Q(5,2)][sum(x>t for t in [2,3,4])]
pts=[Q(i,20) for i in range(121) if Q(i,20) not in [Q(3,2),Q(5,2),Q(7,2),Q(9,2),2,3,4]]
check('native regression intervals match direct nearest-neighbour calculation',all(knn(x,k,data)==stated(x,k) for x in pts for k in [1,2,5]),dict(test_points=len(pts),k_values=[1,2,5]))
# Exact integration of x^2 and 1-x^2, no numerical quadrature dependency.
a=Q(1,5)
r1=a**3/3+(1-Q(1,3))-(a-a**3/3)
check('classification exact test error',r1==Q(59,125) and r1>Q(1,3),str(r1))
# Independently integrate via midpoint quadrature for a second arithmetic route.
m=20000
quad=mean([(x*x if x<.2 else 1-x*x) for x in [(i+.5)/m for i in range(m)]])
check('classification quadrature agrees',abs(quad-float(r1))<1e-8,quad)
d2=[(1,1),(2,0),(4,2),(7,5),(11,9)]
pred=[knn(x,1,d2[:i]+d2[i+1:]) for i,(x,y) in enumerate(d2)]
loss=[(y-pred[i])**2 for i,(x,y) in enumerate(d2)]
check('five-fold spoken answer recomputed',loss==[1,1,4,9,16] and mean(loss)==Q(31,5),dict(predictions=pred,losses=loss,mean=mean(loss)))
# Exact finite bias/variance decomposition with independent training and test noise.
values=[Q(1),Q(3),Q(5)] # estimator; truth f=2; U*=+-2.
f=Q(2);us=[Q(-2),Q(2)];ev=mean(values)
lhs=mean([(h-f-u)**2 for h,u in product(values,us)])
rhs=(ev-f)**2+mean([(h-ev)**2 for h in values])+mean([u*u for u in us])
check('bias-variance identity finite independent distribution',lhs==rhs,dict(mse=str(lhs),squared_bias=str((ev-f)**2),variance=str(mean([(h-ev)**2 for h in values])),noise_variance=4))
# Fixed design X=[1,x] for x=-1,0,1. X'X diagonal=(3,2).
xs=[Q(-1),Q(0),Q(1)];beta=[Q(2),Q(3)]
rows=[]
for errors in product([Q(-1),Q(1)],repeat=3):
 y=[beta[0]+beta[1]*x+u for x,u in zip(xs,errors)]
 bh=[mean(y),sum(x*yy for x,yy in zip(xs,y))/2]
 rows.append((y,bh))
ebh=[mean([bh[j] for _,bh in rows]) for j in [0,1]]
check('OLS conditional/unconditional unbiasedness exact finite noise',ebh==beta,[str(x) for x in ebh])
v0=mean([(bh[0]-beta[0])**2 for _,bh in rows]);v1=mean([(bh[1]-beta[1])**2 for _,bh in rows]);cov=mean([(bh[0]-beta[0])*(bh[1]-beta[1]) for _,bh in rows])
check('OLS covariance sigma2(XtX)^-1',v0==Q(1,3) and v1==Q(1,2) and cov==0,dict(intercept=str(v0),slope=str(v1)))
xstar=Q(2)
pv=mean([((bh[0]+xstar*bh[1])-(beta[0]+xstar*beta[1]))**2 for _,bh in rows])
check('OLS prediction variance quadratic form',pv==Q(1,3)+4*Q(1,2),str(pv))
# In-sample optimism, conditional design fixed; fresh labels independent.
train=[];fresh=[];fitted=[]
for y,bh in rows:
 fit=[bh[0]+bh[1]*x for x in xs];fitted.append(fit)
 train.append(mean([(yi-hi)**2 for yi,hi in zip(y,fit)]))
 fresh.append(mean([mean([(beta[0]+beta[1]*x+u-hi)**2 for u in [Q(-1),Q(1)]]) for x,hi in zip(xs,fit)]))
covs=[]
for i,x in enumerate(xs):
 ey=mean([y[i] for y,_ in rows]);eh=mean([fit[i] for fit in fitted])
 covs.append(mean([(rows[j][0][i]-ey)*(fitted[j][i]-eh) for j in range(len(rows))]))
optimism=mean(fresh)-mean(train)
check('optimism covariance identity exact',optimism==2*mean(covs) and sum(covs)==2,dict(optimism=str(optimism),degrees_of_freedom=str(sum(covs))))
check('curse of dimensionality calculation',abs(100000*.6**20-3.656158440062973)<1e-10,dict(expected_d20=100000*.6**20,rgb_features=200*200*3,grid_d3=10**3))
# Binary bound cannot hold as stated for all multiclass distributions.
bayes=Q(2,3)
check('three-class counterexample to binary-only sharp bound',bayes>2*bayes*(1-bayes),dict(actual=str(bayes),incorrect_bound=str(2*bayes*(1-bayes))))
# Explicit symmetric finite-target NFL average: two independent unknown labels.
nfl=[]
for rule in [lambda seen:seen,lambda seen:1-seen,lambda seen:0,lambda seen:1]:
 nfl.append(mean([int(rule(a)!=b) for a,b in product([0,1],repeat=2)]))
check('finite symmetric No Free Lunch illustration',nfl==[.5]*4,nfl)
# Fresh independent simulation, not supplied code: a sanity check only.
rng=random.Random(319)
d=5;n=10;trials=20000;riskmean=0.;riskjs=0.
for _ in range(trials):
 z=[rng.gauss(0,1/math.sqrt(n)) for _ in range(d)]
 norm=sum(v*v for v in z);factor=max(0,1-(d-2)/(n*norm)) if norm else 0
 riskmean+=norm;riskjs+=factor*factor*norm
riskmean/=trials;riskjs/=trials
check('James-Stein unit-variance null-mean simulation sanity',riskjs<riskmean and abs(riskmean-d/n)<.03,dict(trials=trials,mean_risk=riskmean,positive_part_risk=riskjs,seed=319,not_a_dominance_proof=True))
result=dict(status='pass' if all(x['passed'] for x in checks) else 'fail',checks=checks,counts=dict(checks=len(checks),passed=sum(x['passed'] for x in checks),slides=len(c['slides']),transcript_lines=sum(t['total_lines'] for t in c['transcripts']),transcript_ranges=sum(len(t['ranges']) for t in c['transcripts']),figures=len(c['figures']),citations=len(cites)),scope='Independent stdlib numerical/algebraic finite sanity checks plus integrity checks; no theorem proofs, no supplied-code execution, no PDF layout verification.',body_sha256=hashlib.sha256(body.encode()).hexdigest())
(OUT/'verification-results.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
for item in checks:
 if not item['passed']:print('FAIL',item)
sys.exit(0 if result['status']=='pass' else 1)
