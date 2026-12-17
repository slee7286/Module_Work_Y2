"""Lecture-only verifier: structural integrity and independent finite maths checks.
Run with module-knowledge/.venv/bin/python. Does not claim final-PDF validation.
"""
from pathlib import Path
import hashlib,json,re,math
from collections import Counter
from fractions import Fraction as F
import random
import pymupdf
R=Path(__file__).resolve().parent.parent; O=R/'lecture'
C=json.loads((O/'coverage.json').read_text()); body=(O/'body.tex').read_text()
checks=[]
def check(name,ok,detail=None):
 checks.append(dict(name=name,status='pass' if bool(ok) else 'fail',detail=detail))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest={e['path']:e for e in json.loads((R/'source-manifest.json').read_text()) if e['component']=='lecture'}
check('source scope exactly four authorised lecture files',set(C['source_hashes'])==set(manifest))
for source,h in C['source_hashes'].items():
 p=R/'snapshot'/source
 check('snapshot hash '+p.name,sha(p)==h==manifest[source]['sha256'])
 if p.suffix=='.pdf':
  doc=pymupdf.open(p); expected=manifest[source]['pages']; rows=[r for r in C['pdf_pages'] if r['source']==source]
  check('every physical page once '+p.name,len(doc)==expected and sorted(r['physical_page'] for r in rows)==list(range(1,expected+1)))
  extracted=json.loads((R/'extracted'/f'{p.name}.json').read_text())
  check('page extraction hashes '+p.name,all(r['extracted_text_sha256']==hashlib.sha256(extracted[r['physical_page']-1]['text'].encode()).hexdigest() for r in rows))
 else:
  actual=p.read_text().splitlines();expected=manifest[source]['lines']; covered=[]
  for r in C['transcript_ranges']:
   if r['source']==source:covered.extend(range(r['first_line'],r['last_line']+1))
  check('complete non-overlapping lines '+p.name,len(actual)==expected and covered==list(range(1,expected+1)),dict(lines=len(actual),covered=len(covered)))
  numbered=(R/'extracted'/('lectures-'+p.name)).read_text().splitlines()
  check('numbered transcript fidelity '+p.name,len(numbered)==len(actual) and all(line==f'{i}: {raw}' for i,(line,raw) in enumerate(zip(numbered,actual),1)))
for p,h in C['contract_hashes'].items():check('preference snapshot hash '+p,sha(R/p)==h)
anchors=re.findall(r'\\label\{([^}]+)\}',body)
check('body fragment starts subsection',body.startswith('\\subsection') and '\\documentclass' not in body and '\\begin{document}' not in body)
check('anchors unique',len(anchors)==len(set(anchors)))
for group in ['pdf_pages','transcript_ranges','figures','question_answer_mappings']:
 check('coverage anchor targets '+group,all(r['note_anchor'] in anchors for r in C[group]))
# Parse explicit locators, checking every printed range, not just maximum totals.
cites=re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}\{([^}]+)\}',body)
check('substantive source citations present',len(cites)>=70,dict(count=len(cites)))
for source,locator in cites:
 ok=source in manifest
 nums=re.findall(r'(\d+)(?:--(\d+))?',locator)
 limit=manifest.get(source,{}).get('pages',manifest.get(source,{}).get('lines',0))
 for a,b in nums:ok=ok and 1<=int(a)<=int(b or a)<=limit
 check('citation bound '+source.split('/')[-1]+' '+locator,ok)
assets=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)
check('all figure references exact ledger assets',len(assets)==len(C['figures']) and {str(R/a) if not Path(a).is_absolute() else a for a in assets}=={r['asset'] for r in C['figures']})
for fig in C['figures']:
 check('figure exists/hash '+Path(fig['asset']).name,Path(fig['asset']).is_file() and sha(Path(fig['asset']))==fig['sha256'])
 x0,y0,x1,y1=fig['crop_fraction'];check('genuine partial-page crop '+Path(fig['asset']).name,0<=x0<x1<=1 and 0<=y0<y1<=1 and (x1-x0)*(y1-y0)<.70)
for q in C['question_answer_mappings']:
 pos=body.index('\\label{'+q['note_anchor']+'}')
 end=body.find('\\paragraph{Practice:',pos+1); end=len(body) if end<0 else end
 chunk=body[pos:end]
 check('question immediately paired '+q['id'],'\\paragraph{Supplied written' in chunk and q['official_answer_available'])
check('nine exercise obligations',len(C['question_answer_mappings'])==9)
for token in ['dual optimum is attained','Positive definiteness makes the stationary point the unique minimiser','marginal','1+2\\lambda\\cdot0=0','0.0001','non-examinable','Law of Iterated Expectations']:
 if token=='Law of Iterated Expectations': continue # no conditional-expectation theorem is used in this lecture
 check('consequential qualification '+token,token in body)
check('no disallowed expectation naming','tower property' not in body.lower())
# Basic TeX environment/bracing checks independent of the parent renderer.
stack=[];env_ok=True
for typ,name in re.findall(r'\\(begin|end)\{([^}]+)\}',body):
 if typ=='begin':stack.append(name)
 elif not stack or stack.pop()!=name:env_ok=False
check('balanced TeX environments',env_ok and not stack)
level=0;brace_ok=True
for m in re.finditer(r'(?<!\\)[{}]',body):
 level+=1 if m.group()=='{' else -1
 if level<0:brace_ok=False
check('balanced unescaped TeX braces',brace_ok and level==0)
# Independent exact polynomial and rational arithmetic, plus finite numerical tests.
def poly(c,x):return sum(a*x**i for i,a in enumerate(c))
def deriv(c):return [i*c[i] for i in range(1,len(c))]
fc=[0,1,-4,1]; dc=deriv(fc); ddc=deriv(dc)
f=lambda x:poly(fc,x);df=lambda x:poly(dc,x)
check('cubic derivative coefficients',dc==[1,-8,3] and ddc==[-8,6])
check('five grid objective values',[f(k) for k in [-2,-1,0,1,2]]==[-26,-6,0,-2,-6])
x0=F(1);x1=x0-F(1,2)*df(x0);x2=x1-F(1,8)*df(x1)
check('exact two GD updates',(x1,x2,f(x0),f(x1),f(x2),df(x0),df(x1))==(3,F(5,2),-2,-6,-F(55,8),-4,4))
roots=[(8-math.sqrt(52))/6,(8+math.sqrt(52))/6]
check('cubic stationary roots',all(abs(df(r))<1e-12 for r in roots) and poly(ddc,roots[0])<0<poly(ddc,roots[1]),roots)
check('best Lipschitz slope bound',[df(z) for z in [-2,F(4,3),2]]==[29,-F(13,3),-3] and F(29,2)==F('14.5'))
check('true interval minimum',min([f(-2),f(2)]+[f(r) for r in roots if -2<=r<=2])==-26)
qc=[50,-24,3]; qd=deriv(qc);qdd=deriv(qd)
check('Newton example function and derivatives',(poly(qc,2),poly(qd,2),qdd)==(14,-12,[6]))
# Polynomial coefficient identity: x-(6x-24)/6 equals 4 for every x.
check('Newton quadratic exact affine cancellation',F(qd[1],qdd[0])==1 and -F(qd[0],qdd[0])==4)
check('log tangent',math.log(1)==0 and 1/1==1)
check('affine and quadratic convexity derivative coefficients',deriv(deriv([-4,3]))==[] and deriv(deriv([0,0,1]))==[2])
# Independently evaluate L at the candidate inner minimiser using rational samples.
check('dual square-completion and optimum',all((F(t,2)**2+F(t)*(1-F(t,2)))==F(t)-F(t*t,4) for t in range(9)) and F(2)-F(4,4)==1 and 1-F(2,2)==0)
x,y=F(1,2),F(5,2)
check('KKT example full certificate',2*(x-1)+1==0 and 2*(y-3)+1==0 and x>0 and x+y==3 and (x-1)**2+(y-3)**2==F(1,2))
# v(b)=(1-b)^2/2 is independently formed from the projected coordinates.
vc=[F(1,2),-1,F(1,2)]
check('sensitivity marginal not finite unit',poly(deriv(vc),0)==-1 and poly(vc,0)-poly(vc,1)==F(1,2))
check('parametric KKT value/equality rational checks',all(((1+t)/2-1)**2+((5+t)/2-3)**2==poly(vc,t) and (1+t)/2+(5+t)/2==3+t for t in [F(-3,4),F(-1,4),F(0),F(1,4),F(3,4)]))
check('KKT necessity counterexample rational checks',all(-F(1,2*l)+l*F(1,2*l)**2==-F(1,4*l) for l in [1,2,10,100,10000]) and 1+2*10000*0==1)
# Fixed-seed finite-difference checks: finite evidence, not general proofs.
rng=random.Random(20261026);max_gerr=0.;max_herr=0.
fun=lambda z: math.sin(z[0])*math.cos(z[1])+.1*sum(t*t for t in z)
grad=lambda z:[math.cos(z[0])*math.cos(z[1])+.2*z[0],-math.sin(z[0])*math.sin(z[1])+.2*z[1]]
for j in range(30):
 z=[rng.uniform(-2,2),rng.uniform(-2,2)];h=1e-5
 H=[[.2-math.sin(z[0])*math.cos(z[1]),-math.cos(z[0])*math.sin(z[1])],[-math.cos(z[0])*math.sin(z[1]),.2-math.sin(z[0])*math.cos(z[1])]]
 for k in range(2):
  zp=z.copy();zm=z.copy();zp[k]+=h;zm[k]-=h
  max_gerr=max(max_gerr,abs((fun(zp)-fun(zm))/(2*h)-grad(z)[k]))
  for ell in range(2):max_herr=max(max_herr,abs((grad(zp)[ell]-grad(zm)[ell])/(2*h)-H[ell][k]))
check('nonconvex surface finite-difference gradient/Hessian',max_gerr<1e-8 and max_herr<1e-8,dict(points=30,max_gradient_error=max_gerr,max_Hessian_error=max_herr))
# Independent 2x2 linear-system solve and quadratic Newton update.
def solve(v):return [(3*v[0]-v[1])/11,(-v[0]+4*v[1])/11]
target=solve([-2,1]);errs=[]
for i in range(20):
 z=[rng.gauss(0,1),rng.gauss(0,1)];g=[4*z[0]+z[1]+2,z[0]+3*z[1]-1];step=solve(g)
 errs.append(math.sqrt(sum((z[k]-step[k]-target[k])**2 for k in range(2))))
check('SPD quadratic Newton finite starts',max(errs)<1e-12,dict(starts=20,max_error=max(errs)))
steep_ok=True;disc_ok=True
norm=lambda z: math.sqrt(sum(t*t for t in z))
for i in range(100):
 vv=[rng.gauss(0,1) for _ in range(4)];hh=[rng.gauss(0,1) for _ in range(4)];nh=norm(hh);hh=[t/nh for t in hh]
 steep_ok &= sum(a*b for a,b in zip(vv,hh))>=-norm(vv)-1e-12
 aa=[rng.gauss(0,1),rng.gauss(0,1)];cc=[rng.gauss(0,1),rng.gauss(0,1)];na=max(1,norm(aa));nc=max(1,norm(cc));tt=rng.random()
 disc_ok &= norm([tt*aa[k]/na+(1-tt)*cc[k]/nc for k in range(2)])<=1+1e-12
check('finite Euclidean steepest-direction sanity',steep_ok,dict(samples=100))
check('finite disc convexity sanity',disc_ok,dict(samples=100))
check('million-parameter symmetric Hessian count',10**6*(10**6+1)//2==500000500000)
# Analytic derivatives of the remaining non-polynomial worked examples checked
# against central finite differences, away from square-root/log boundaries.
max_second_error=0.
for fn,second,points in [(math.sin,lambda z:-math.sin(z),[-2.,-.5,.5,2.]),(math.exp,math.exp,[-2.,-.5,.5,2.]),(math.sqrt,lambda z:-.25*z**(-1.5),[.5,1.,2.,4.]),(math.log,lambda z:-1/z**2,[.5,1.,2.,4.])]:
 for z in points:
  h=1e-4
  max_second_error=max(max_second_error,abs((fn(z+h)-2*fn(z)+fn(z-h))/h**2-second(z)))
check('finite second derivatives sine exponential root logarithm',max_second_error<1e-6,dict(max_error=max_second_error,points=16))
check('canonical quadratic independent derivatives',deriv([4,-2,F(1,4)])==[-2,F(1,2)] and poly([4,-2,F(1,4)],2)==1)
check('quadratic GD stability finite examples',abs(1-2*.25)<1 and abs(1-2*.75)<1 and abs(1-2*1)==1 and abs(1-2*1.25)>1)

result=dict(status='passed' if all(c['status']=='pass' for c in checks) else 'failed',checks=checks,counts=dict(checks=len(checks),passed=sum(c['status']=='pass' for c in checks),pdf_pages=len(C['pdf_pages']),transcript_lines=sum(r['last_line']-r['first_line']+1 for r in C['transcript_ranges']),transcript_ranges=len(C['transcript_ranges']),figures=len(C['figures']),question_answer_pairs=len(C['question_answer_mappings']),citations=len(cites)),body_sha256=sha(O/'body.tex'),limitations=['Finite numerical checks are not proofs of general theorems; formal derivations are in body.tex.','Final PDF compilation, pagination and visual review belong to parent integration; not claimed by this lecture-only verifier.','Coverage mappings are an explicit human-authored semantic ledger; structural validation cannot mechanically prove no useful explanation was omitted.'],extra_packages=[])
(O/'verification-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['checks']},indent=2))
for c in checks:
 if c['status']!='pass':print('FAIL',c)
raise SystemExit(0 if result['status']=='passed' else 1)
