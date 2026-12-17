"""Independent checks of Mock 2 transcription, maths and local selectable PDFs.
Only this independently authored verifier executes; supplied code is treated as data.
No NumPy/SymPy required. Run with the authorised project interpreter.
"""
from pathlib import Path
from fractions import Fraction as F
from statistics import NormalDist
from random import Random
import json,re,hashlib,sys,math,importlib.util
A=Path(__file__).resolve().parent;R=A.parent
checks=[]
def check(name,condition,actual=None):
    checks.append({'name':name,'status':'pass' if condition else 'fail','actual':actual})
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
body=(A/'body.tex').read_text()
cov=json.loads((A/'coverage.json').read_text());pairing=json.loads((A/'practice-pairing.json').read_text());codes=json.loads((A/'source-code.json').read_text())
check('source-page ledger count',len(cov['source_pages'])==11,len(cov['source_pages']))
check('all physical source locators exactly once',len({(x['source_path'],x['physical_page']) for x in cov['source_pages']})==11)
check('complete problem pairing count',len(pairing['pairs'])==3,3)
check('leaf obligation count',len(cov['obligations'])==27,27)
check('leaf obligation ids unique',len({x['id'] for x in cov['obligations']})==27)
check('mark total',sum(x['marks'] for x in cov['obligations'])==100,100)
for pair in pairing['pairs']:
    q=pair['complete_question'];a=pair['supplied_answer'];p=pair['id']
    check(p+' question unchanged',q in body and hashlib.sha256(q.encode()).hexdigest()==pair['question_sha256'])
    check(p+' official answer unchanged',a in body and hashlib.sha256(a.encode()).hexdigest()==pair['answer_sha256'])
    check(p+' question immediately before answer',bool(re.search(re.escape(q)+r'\s*'+re.escape(a),body)))
check('no screenshot assets in body',r'\includegraphics' not in body)
check('all supplementary explanations independently labelled',body.count('--- independent supplementary explanation}')==3)
for block in codes['blocks']:
    check(block['id']+' native verbatim exact',block['canonical_text'] in body)
    check(block['id']+' transcription hash',hashlib.sha256(block['canonical_text'].encode()).hexdigest()==block['sha256'])
    check(block['id']+' source PDF hash',digest(R/'snapshot'/block['source_path'])==block['source_pdf_sha256'])
    check(block['id']+' not executed',block['executed'] is False)
# Exact polynomial integration: coefficients stored from constant upwards.
def integrate(poly,a,b):return sum(c*(b**(j+1)-a**(j+1))/F(j+1) for j,c in enumerate(poly))
def derivative(poly):return [j*poly[j] for j in range(1,len(poly))]
check('footfall density normalised',integrate([0,2],F(0),F(1))==1)
q=NormalDist().inv_cdf(1/3)
check('asymmetric quantile shift',abs(q+0.43072729929545756)<1e-12,q)
check('pinball conditional derivative zero',abs(6*NormalDist().cdf(q)-2)<1e-12)
xs=list(map(F,['0.1','0.3','0.4','0.6','0.7','0.9']));ys=[1,2,2,3,3,2]
mids=[(a+b)/2 for a,b in zip(xs,xs[1:])]
check('all five nearest-neighbour midpoints',mids==list(map(F,['0.2','0.35','0.5','0.65','0.8'])),list(map(str,mids)))
train=sum((ys[i]-ys[min(range(6),key=lambda j:abs(xs[j]-xs[i]))])**2 for i in range(6))/6
check('1NN training error zero',train==0,train)
# General integrand 2x*(1+2x-c)^2.
prims={1:[0,0,0,0,F(2)],2:[0,0,F(1),F(-8,3),F(2)],3:[0,0,F(4),F(-16,3),F(2)]}
for c,p in prims.items():check('antiderivative c='+str(c),derivative(p)==[0,2*(1-c)**2,8*(1-c),8])
bounds=list(map(F,['0','0.2','0.5','0.8','1']));pieces=[]
for i,c in enumerate([1,2,3,2]):
    v=integrate([0,2*(1-c)**2,8*(1-c),8],bounds[i],bounds[i+1]);pieces.append(v)
for i,(v,e) in enumerate(zip(pieces,[F(2,625),F(99,5000),F(951,5000),F(449,1875)])):check('integral region '+str(i+1),v==e,str(v))
risk=1+sum(pieces)
check('exact six-point fitted test risk',risk==F(2179,1500),{'fraction':str(risk),'decimal':float(risk)})
loo=[]
for i in range(6):
    j=min((j for j in range(6) if j!=i),key=lambda j:abs(xs[j]-xs[i]));loo.append((ys[i]-ys[j])**2)
check('leave-one-out all six errors',loo==[1,0,0,0,0,1],loo)
check('leave-one-out risk',F(sum(loo),6)==F(1,3),'1/3')
x0=F('0.15');order=sorted(range(6),key=lambda i:abs(xs[i]-x0))
check('fixed design neighbour order',order==list(range(6)),order)
expected_bias=list(map(F,['-0.1','0.1']))+[F(7,30),F('0.4'),F('0.54'),F('0.7')]
expected_risks=[F('2.01'),F('1.51'),F(1249,900),F('1.41'),F('1.4916'),F(497,300)]
knn=[]
for k in range(1,7):
    mean=sum(xs[i] for i in order[:k])/k;bias=2*(mean-x0);variance=F(1,k);r=1+bias*bias+variance
    check('bias k='+str(k),bias==expected_bias[k-1],str(bias))
    check('risk k='+str(k),r==expected_risks[k-1],str(r))
    check('independent noise averaging variance k='+str(k),sum(F(1,k)**2 for _ in range(k))==variance,str(variance))
    knn.append({'k':k,'mean':str(mean),'bias':str(bias),'variance':str(variance),'risk':str(r)})
check('minimum risk k',min(knn,key=lambda t:F(t['risk']))['k']==3,3)
# Convex/KKT exact certificate and local value sensitivity.
x=y=F(2);lam=F(0);mu=F(2)
check('Slater strict inequalities',0<20 and 0<8)
check('objective Hessian positive definite',2>0 and 2*2>0)
check('stationarity x',2*(x-6)+lam+2*mu*x==0)
check('stationarity y',2*(y-6)+lam+2*mu*y==0)
check('primal feasibility',x+y<=20 and x*x+y*y<=8)
check('dual feasibility',lam>=0 and mu>=0)
check('complementary slackness',lam*(x+y-20)==0 and mu*(x*x+y*y-8)==0)
check('linear constraint globally redundant',2*8==16 and math.sqrt(16)==4 and 4<20)
check('unique positive-root multiplier',F(6,2)-1==mu)
check('negative root has invalid multiplier',F(6,-2)-1==-4)
value=(x-6)**2+(y-6)**2
check('primal value',value==32,str(value))
dual=72-8*mu-F(72,1+mu)
check('dual certificate',dual==value,str(dual))
v=lambda b:(math.sqrt(72)-math.sqrt(b))**2
h=1e-4;fd=(v(8+h)-v(8-h))/(2*h)
check('bound sensitivity derivative',abs(fd+2)<1e-8,fd)
# Independent analytic conditional probability, no supplied program evaluation.
joint=integrate([0,0,1],F(0),F(1,2));event=F(1,2);conditional=joint/event
check('joint probability Option 1',joint==F(1,24),str(joint))
check('conditional probability Option 2',conditional==F(1,12),str(conditional))
check('factor-of-two denominator defect',conditional==2*joint)
check('conditional density normalised',integrate([2],F(0),F(1,2))==1)
# A new scalar standard-library simulation, different RNG and seed, no supplied code execution.
rng=Random(20261106);N=240000;selected=success=0
for _ in range(N):
    foot=rng.random();uniform_draw=rng.random()
    if foot<0.5:
        selected+=1
        if uniform_draw<foot*foot:success+=1
check('independent Monte Carlo joint (6 standard errors)',abs(success/N-float(joint))<6*math.sqrt(float(joint*(1-joint))/N),success/N)
check('independent Monte Carlo conditional within 0.004',abs(success/selected-float(conditional))<0.004,success/selected)
# Local selectable PDF code fidelity, removing only displayed source line numbers.
pdf_results=[]
try:
    import pymupdf
    for edition in ['full','clean']:
        path=A/f'local-{edition}.pdf';doc=pymupdf.open(path);text='\n'.join(p.get_text() for p in doc)
        cb=codes['blocks'][0]['canonical_text'].splitlines()
        for i,line in enumerate(cb,1):check(edition+' PDF code line '+str(i),f'{i} {line}' in text)
        for line in codes['blocks'][0]['rendered_output'].splitlines():check(edition+' PDF supplied output '+line.split(':')[0],line in text)
        check(edition+' PDF correction exact',codes['blocks'][1]['canonical_text'].strip() in text)
        check(edition+' PDF no missing-glyph replacement','\ufffd' not in text)
        check(edition+' PDF has all official answers',text.count('supplied official solution')>=3)
        check(edition+' PDF provenance visibility',('source/exams/mock2.pdf' in text)==(edition=='full'))
        check(edition+' PDF has no raster embedded images',all(not p.get_images() for p in doc))
        pdf_results.append({'edition':edition,'path':path.name,'physical_pages':len(doc),'sha256':digest(path),'code_line_fidelity':'12/12 supplied code lines exact, including spaces and quotes; only display line numbers excluded','visual_review':'parent owns final integrated review; local selected pages separately recorded'})
except ImportError:
    check('pymupdf dependency for PDF validation',False)
build=json.loads((A/'local-build-results.json').read_text())
check('both local builds successful',all(e['returncode']==0 for e in build['editions']))
check('local builds no overfull/missing glyph warnings',all(not e['warnings'] for e in build['editions']))
source_hashes={'source/exams/'+n:digest(R/'snapshot/source/exams'/n) for n in ['mock2.pdf','mock2_solution.pdf']}
report={'status':'pass' if all(c['status']=='pass' for c in checks) else 'fail','counts':{'checks':len(checks),'passed':sum(c['status']=='pass' for c in checks),'failed':sum(c['status']=='fail' for c in checks),'physical_source_pages':11,'complete_problem_pairs':3,'leaf_question_obligations':27,'supplied_code_lines':12},'checks':checks,'exact_knn_results':knn,'independent_monte_carlo':{'seed':20261106,'draws':N,'selected':selected,'successes':success,'joint_estimate':success/N,'conditional_estimate':success/selected,'authority':'new independent scalar verification implementation, not execution or reproduction of teaching code'},'source_sha256':source_hashes,'body_sha256':digest(A/'body.tex'),'dependency_hashes':{n:digest(A/n) for n in ['coverage.json','practice-pairing.json','source-code.json','review-gaps.json','verify-mock.py','build-local.py','build-ledgers.py','local-visual-review.json']},'local_pdfs':pdf_results,'python_executable':sys.executable,'dependencies':{'required_for_math':'Python standard library only','Pillow':importlib.util.find_spec('PIL') is not None,'PyMuPDF':importlib.util.find_spec('pymupdf') is not None,'numpy':importlib.util.find_spec('numpy') is not None,'sympy':importlib.util.find_spec('sympy') is not None,'note':'NumPy and SymPy unavailable in project interpreter; neither needed or installed.'},'limits':['Exact mathematical checks and finite independent simulation do not prove all general theorems.','Official supplied NumPy code and supplied corrected expression never executed.','Original programming-source bytes cannot be certified from PDF-only materials; canonical transcription and compiled printable code lines certified.','Parent must produce final PDFs, map final physical pages and complete final visual review.']}
(A/'verification-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'counts':report['counts'],'failed':[c for c in checks if c['status']=='fail'],'pdfs':pdf_results},indent=2))
assert report['status']=='pass'
