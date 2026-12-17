"""Independent maths, structural and native PDF checks; never execute source code."""
from pathlib import Path
from fractions import Fraction as F
import math,random,json,re,hashlib,statistics,sys
import pymupdf
A=Path(__file__).resolve().parent;R=A.parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[];numerics={}
def check(name,condition,detail=None):
    checks.append({'name':name,'passed':bool(condition),**({'detail':detail} if detail is not None else {})})
def close(a,b,tol=1e-10):return abs(a-b)<=tol
body=(A/'body.tex').read_text()
coverage=json.loads((A/'coverage.json').read_text());pairs=json.loads((A/'practice-pairing.json').read_text())['pairs'];code=json.loads((A/'source-code.json').read_text())['blocks']
check('frozen source manifest hashes',all(sha(R/'snapshot'/item['path'])==item['sha256'] for item in json.loads((R/'source-manifest.json').read_text())))
check('all ten physical pages accounted',len(coverage['pages'])==10 and len({(p['source'],p['physical_page']) for p in coverage['pages']})==10)
for name,count in [('mock1.pdf',4),('mock1_solution.pdf',6)]:
    with pymupdf.open(R/'snapshot/source/exams'/name) as doc: check(name+' actual page count',len(doc)==count)
    textjson=json.loads((R/'extracted'/f'{name}.json').read_text())
    check(name+' extracted pages',len(textjson)==count)
check('27 subpart obligations',len(coverage['obligations'])==27 and len({o['id'] for o in coverage['obligations']})==27)
check('100 marks',sum(o['points'] for o in coverage['obligations'])==100)
check('native body is fragment',not re.search(r'\\(?:documentclass|usepackage|section)\b',body))
check('no image or external input dependencies',not re.search(r'\\(?:includegraphics|input|include)\b',body))
for p in pairs:
    check(p['id']+' complete question/answer strings retained',p['question_latex'] in body and p['answer_latex'] in body and p['complete_question'])
    check(p['id']+' official answer follows full question',body.index(p['question_latex'])<body.index(p['answer_latex']))
    for o in p['subparts']:
        marker='\\textbf{'+o['part']+(' ' if p['id']!='mock1-p3' or o['part'] not in ['6','7'] else ' ')
        check(o['id']+' supplied answer heading',marker in p['answer_latex'])
check('problem order',body.index(pairs[0]['answer_latex'])<body.index(pairs[1]['question_latex'])<body.index(pairs[1]['answer_latex'])<body.index(pairs[2]['question_latex']))
# Exact arithmetic and independent numerical quadrature.
def simpson(fn,a,b,n=20000):
    assert n%2==0
    h=(b-a)/n
    return h/3*(fn(a)+fn(b)+4*sum(fn(a+i*h) for i in range(1,n,2))+2*sum(fn(a+i*h) for i in range(2,n,2)))
check('density integrates to one',close(simpson(lambda x:2*x,0,1),1))
check('cost crossing',50*F(1,51)==1-F(1,51))
t=F(107,200);rstar=F(1,4);risk=F(1,2)-t*t+t**4
check('Bayes risk numerical integral',close(simpson(lambda x:2*x**3,0,1/math.sqrt(2))+simpson(lambda x:2*x*(1-x*x),1/math.sqrt(2),1),float(rstar)))
check('fixed 1NN exact risk',risk==F('0.295699750625'))
check('fixed 1NN numerical integral',close(simpson(lambda x:2*x**3,0,float(t))+simpson(lambda x:2*x*(1-x*x),float(t),1),float(risk)))
check('excess risk identity',risk-rstar==(t*t-F(1,2))**2)
xs=list(map(F,['0.08','0.22','0.47','0.60','0.83','0.95']));ys=[0,0,0,1,1,1]
neighbours=[]
for i,x in enumerate(xs):
    distances=[(abs(x-z),j) for j,z in enumerate(xs) if i!=j];distances.sort()
    check('LOO unique neighbour '+str(i+1),distances[0][0]<distances[1][0]);neighbours.append(distances[0][1])
errors=sum(ys[i]!=ys[j] for i,j in enumerate(neighbours))
check('all LOO neighbours',neighbours==[1,0,3,2,5,4]);check('LOO error',F(errors,6)==F(1,3))
bound=2*rstar*(1-rstar);asym=simpson(lambda x:4*x**3*(1-x*x),0,1)
check('Cover Hart bound',bound==F(3,8));check('exact asymptotic risk',close(asym,1/3) and asym<=float(bound))
numerics['classification']={'bayes_risk':float(rstar),'cost_threshold_eta':1/51,'cost_threshold_x':1/math.sqrt(51),'bayes_threshold_x':1/math.sqrt(2),'one_nn_boundary':float(t),'one_nn_risk':float(risk),'one_nn_risk_exact':str(risk),'loo_neighbour_indices_one_based':[j+1 for j in neighbours],'loo_errors':errors,'loo_estimate':errors/6,'asymptotic_bound':float(bound),'asymptotic_risk_integral':asym}
x,y,lam,mu=0,3,4,0
check('KKT primal and dual feasible',x+y<=3 and x*x+y*y<=20 and min(lam,mu)>=0)
check('KKT stationarity',2*(x-2)+lam+2*mu*x==0 and 2*(y-5)+lam+2*mu*y==0)
check('KKT complementary slackness',lam*(x+y-3)==0 and mu*(x*x+y*y-20)==0)
check('objective 8',(x-2)**2+(y-5)**2==8)
active=[]
for delta in [math.sqrt(31),-math.sqrt(31)]:
    xx,yy=(3+delta)/2,(3-delta)/2;mm=-1-3/delta;ll=4-3*mm
    check('both active stationarity '+str(delta),close(2*(xx-2)+ll+2*mm*xx,0) and close(2*(yy-5)+ll+2*mm*yy,0))
    check('both active negative disk multiplier '+str(delta),mm<0)
    active.append({'x':xx,'y':yy,'lambda':ll,'mu':mm})
check('disk only violates line',7*math.sqrt(20/29)>3)
# Independently expand global certificate at a grid, supplement symbolic expansion in body.
check('global Lagrangian certificate identity',all(close((xx-2)**2+(yy-5)**2+4*(xx+yy-3),xx*xx+(yy-3)**2+8) for xx in [-5,-1,0,2,4] for yy in [-5,-1,0,3,5]))
eps=1e-4;value=lambda b:(7-b)**2/2
check('value derivative -4',close((value(3+eps)-value(3-eps))/(2*eps),-4,1e-8))
check('local perturbed disk slack',all(((b-3)/2)**2+((b+3)/2)**2<20 for b in [2.9,3,3.1]))
numerics['optimisation']={'x':x,'y':y,'lambda':lam,'mu':mu,'objective':8,'both_active_rejected':active,'central_value_derivative':(value(3+eps)-value(3-eps))/(2*eps)}
# Independent simulation of sufficient statistic, not supplied NumPy code or dataset sampler.
def independent_mc(mean_scalar,seed,N=200000):
    rng=random.Random(seed);n=10;d=5;ols=[];js=[];diff=[]
    for _ in range(N):
        z=[mean_scalar+rng.gauss(0,1)/math.sqrt(n) for j in range(d)]
        q=sum(v*v for v in z);c=max(0,1-(d-2)/(n*q)) if q else 0
        eo=sum((v-mean_scalar)**2 for v in z);ej=sum((c*v-mean_scalar)**2 for v in z)
        ols.append(eo);js.append(ej);diff.append(ej-eo)
    result={k:statistics.fmean(v) for k,v in [('ols',ols),('js',js),('difference_js_minus_ols',diff)]}
    result.update({'ols_se':statistics.stdev(ols)/math.sqrt(N),'js_se':statistics.stdev(js)/math.sqrt(N),'paired_difference_se':statistics.stdev(diff)/math.sqrt(N),'replications':N,'seed':seed,'d':d,'n':n,'mu_all_coordinates':mean_scalar})
    return result
mc1=independent_mc(1,73129);mc0=independent_mc(0,73130)
# Chi-square(5) quadrature, Q>3; integrate to 120 with negligible gamma tail.
a=3;d=5;n=10
chi=lambda q:q**(d/2-1)*math.exp(-q/2)/(2**(d/2)*math.gamma(d/2))
zero_risk=simpson(lambda q:((q-a)**2/q)*chi(q)/n,a,120,60000)
for tag,mc in [('ones',mc1),('zero',mc0)]:
    check('OLS mean within six MC standard errors '+tag,abs(mc['ols']-.5)<6*mc['ols_se'])
    check('JS improvement significant '+tag,mc['difference_js_minus_ols']+6*mc['paired_difference_se']<0)
check('zero positive-part quadrature vs MC',abs(mc0['js']-zero_risk)<6*mc0['js_se'])
check('larger improvement near zero',mc0['difference_js_minus_ols']<mc1['difference_js_minus_ols'])
check('printed independent MC figures match execution',all(f'{v:.6f}' in body for m in [mc1,mc0] for v in [m['ols'],m['js'],m['difference_js_minus_ols'],m['paired_difference_se']]))
numerics['james_stein']={'sampler':'stdlib random.Random.gauss on mean vector distribution; no supplied code executed','ones':mc1,'zero':mc0,'positive_part_zero_risk_quadrature':zero_risk,'quadrature_range_Q':[3,120],'quadrature_subintervals':60000}
# Recover literal code using fixed-width glyph coordinates. This retains spaces missing
# from ordinary PDF text extraction after Unicode minus, indentation and blank lines.
def recover_code(doc,canonical):
    expected=canonical.splitlines();start=expected[0];rows=[]
    for pn,p in enumerate(doc):
        for b in p.get_text('rawdict')['blocks']:
            for l in b.get('lines',[]):
                chars=[c for s in l['spans'] if 'Mono' in s['font'] and 9.8<s['size']<10.1 for c in s['chars']]
                if chars:rows.append((pn,chars))
    candidate=[]
    for pn,chars in rows:
        while chars and chars[0]['c'].isspace(): chars=chars[1:]
        if ''.join(c['c'] for c in chars)==start:
            x0=chars[0]['origin'][0];y0=chars[0]['origin'][1];pitch=chars[1]['origin'][0]-x0
            page_rows=[cs for pp,cs in rows if pp==pn and cs[0]['origin'][1]>=y0-.01]
            following=sorted(set(round(cs[0]['origin'][1]-y0,3) for cs in page_rows if cs[0]['origin'][1]>y0+.01))
            next_nonblank=next(i for i,line in enumerate(expected[1:],1) if line)
            step=following[0]/next_nonblank
            lines=[]
            for i,exp in enumerate(expected):
                at=[cs for cs in page_rows if abs(cs[0]['origin'][1]-(y0+i*step))<.03]
                out={}
                for cs in at:
                    for c in cs:
                        col=round((c['origin'][0]-x0)/pitch)
                        if col>=0:out[col]=c['c']
                line=''.join(out.get(j,' ') for j in range(max(out,default=-1)+1))
                lines.append(line)
            result='\n'.join(lines)
            candidate.append({'physical_page':pn+1,'text':result,'exact':result==canonical})
    return candidate
artifacts=[]
for edition in ['clean','full']:
    pdf=A/f'local-{edition}.pdf';log=(A/f'local-{edition}.log').read_text(errors='replace')
    with pymupdf.open(pdf) as doc:
        texts=[p.get_text() for p in doc];alltext='\n'.join(texts)
        check(edition+' no overfull boxes','Overfull' not in log)
        check(edition+' no missing glyphs','Missing character:' not in log and '\ufffd' not in alltext)
        check(edition+' native text no images',all(not p.get_images() for p in doc))
        check(edition+' navigation',bool(doc.get_toc()) and 'Contents' in alltext)
        check(edition+' source visibility',('source/exams/' in alltext)==(edition=='full'))
        check(edition+' authority retained','Complete supplied official solution: Problem 1' in alltext)
        normaltext=re.sub(r'\s+',' ',alltext)
        check(edition+' important qualifications retained','not Python subtraction tokens' in normaltext and 'not a complete replacement implementation' in normaltext)
        for cb in code:
            result=recover_code(doc,cb['canonical_text']);matches=[x for x in result if x['exact']]
            check(edition+' code printable characters/whitespace '+cb['id'],bool(matches),result)
        artifacts.append({'edition':edition,'pdf':str(pdf),'pages':len(doc),'sha256':sha(pdf)})
# Hash every actual input dependency (no TeX transclusions or figures in body).
dependencies=[A/'local-clean.tex',A/'local-full.tex',A/'README.md',A/'local-visual-review.json',R/'source-manifest.json',A/'body.tex',A/'coverage.json',A/'practice-pairing.json',A/'source-code.json',A/'review-gaps.json',A/'build-ledgers.py',A/'build-local.py',A/'verify-mock.py',Path('/home/siheon/projects/module-knowledge/scripts/build-pdf.sh'),R/'preferences-snapshot.json',*sorted((R/'authoring-contract').glob('*')),*sorted((R/'snapshot/source/exams').glob('*.pdf')),*sorted((R/'extracted').glob('*')),*sorted((R/'source-renders').glob('*/*.png'))]
failed=[x for x in checks if not x['passed']]
report={'status':'passed' if not failed else 'failed','check_count':len(checks),'passed_count':len(checks)-len(failed),'failure_count':len(failed),'counts':{'source_files':2,'source_physical_pages':10,'problem_pairs':3,'subpart_obligations':27,'marks':100,'source_code_blocks':2,'source_code_executions':0,'external_model_calls':0},'checks':checks,'independent_calculations':numerics,'body_sha256':sha(A/'body.tex'),'source_hashes':{str(p.relative_to(R)):sha(p) for p in sorted((R/'snapshot/source/exams').glob('*.pdf'))},'dependency_hashes':{str(p):sha(p) for p in dependencies},'body_transclusions':[],'artifacts':artifacts,'scope':'Authoring/local wrappers only; parent owns final integration, final PDF page maps and visual review.','build_warning':'Tectonic emits lineno.sty line 296 invalid UTF-8 in dependency; compiled PDFs separately checked for replacement glyphs and missing characters. Font absolute-path portability warnings remain.','interpreter':sys.executable,'teaching_code_executed':False}
(A/'verification-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in report.items() if k in ['status','check_count','passed_count','failure_count','counts','independent_calculations','artifacts']},indent=2))
if failed:print(json.dumps(failed,indent=2,ensure_ascii=False))
assert not failed
