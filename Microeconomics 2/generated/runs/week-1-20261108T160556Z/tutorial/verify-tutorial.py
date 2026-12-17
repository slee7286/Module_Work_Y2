#!/home/siheon/projects/module-knowledge/.venv/bin/python
"""Independent verifier: reads actual PDFs, not authoring builders; no network/teaching code.
Run from any cwd. Writes only tutorial/verification-results.json and dependency hashes.
Checks source bytes, full question wording, page accounting, native figures/inputs,
math structure, and recomputes economics through separate numerical methods.
Does not claim final PDF fidelity: the parent assembler must test that separately.
"""
from pathlib import Path
import hashlib, json, math, re
from fractions import Fraction
import pymupdf as fitz
P=Path(__file__).resolve().parent
R=P.parent
checks=[]
def check(name,ok,detail=None):
    checks.append({'name':name,'passed':bool(ok),'detail':detail})
def read(name):return json.loads((P/name).read_text())
def norm(s):return ' '.join(s.split())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unescape(s):
    s=re.sub(r'\\textbf\{(\([a-d]\))\}',r'\1',s)
    for a,b in [(r'\%', '%'),(r'\&','&'),(r'\_','_'),(r'\#','#'),(r'\$','$')]:s=s.replace(a,b)
    return norm(s)
# Source accounting and hashes use only the two authorised paths.
inputs=read('input-hashes.json');raw={};docs={}
for f in inputs:
    path=R/'snapshot'/f['path']; check('source-hash:'+f['path'],digest(path)==f['sha256'])
    d=fitz.open(path); docs[f['path']]=d;raw[f['path']]=[pg.get_text() for pg in d]
PS='source/tutorials/2026-10-08_01/PS 1.pdf'
S='source/tutorials/2026-10-08_01/Tutorial 1 slides.pdf'
check('source-page-counts',len(raw[PS])==2 and len(raw[S])==38,{k:len(v) for k,v in raw.items()})
# Independent full-question extraction: locate source numbered starts, remove only headers/footers.
pages=raw[PS]
t0=pages[0][pages[0].index('1. Suppose'):]
t0=re.sub(r'\n1\s*$', '',t0)
t1=re.sub(r'\n2\s*$', '',pages[1]);text=t0+'\n'+t1
splits=[text.index(s) for s in ['1. Suppose','2. You run','3. Tickets','4. Consider']]+[len(text)]
pairs=read('practice-pairing.json')['pairs'];byid={x['id']:x for x in pairs}
for i in range(1,5):
    expected=norm(text[splits[i-1]:splits[i]])
    actual=byid[f'PS1-Q{i}'];tex=(R/actual['question_tex']).read_text()
    check(f'full-source-question-PS1-Q{i}',expected==actual['complete_question']==unescape(tex),{'source_characters':len(expected),'native_characters':len(unescape(tex))})
    check(f'all-subparts-PS1-Q{i}',re.findall(r'\(([a-d])\)',expected)==re.findall(r'\(([a-d])\)',unescape(tex)))
extra='Extra Question: Why do you think the restaurant is a monopoly, and why it is not?'
check('distinct-tutorial-extra-question',extra in norm(raw[S][23]) and byid['T1-EX1']['complete_question']==extra)
check('practice-pair-count',len(pairs)==5)
ledger=read('question-ledger.json')
expected_ids=['PS1-Q1'+s for s in 'abcd']+['PS1-Q2'+s for s in 'abcd']+['PS1-Q3']+['PS1-Q4'+s for s in 'abc']+['T1-EX1']
check('stable-subpart-ledger',sorted(x['id'] for x in ledger)==sorted(expected_ids),{'entries':len(ledger)})
check('permission-gated-official-source',all(p['deferred_crossweek_links'][0]['read'] is False and p['deferred_crossweek_links'][0]['status']=='deferred_permission_gate' for p in pairs if p['id'].startswith('PS1-')))
body=(P/'body.tex').read_text()
check('fragment-no-preamble-or-section',not re.search(r'\\(?:documentclass|begin\{document\}|section\b)',body))
for i,q in enumerate(pairs):
    qname=Path(q['question_tex']).name
    qpos=body.index('\\input{tutorial/'+qname+'}')
    apos=body.index('\\label{'+q['answer_anchor']+'}')
    # Each next problem's question occurs after this problem's answer anchor.
    nexts=[body.index('\\input{tutorial/'+Path(z['question_tex']).name+'}') for z in pairs if z['id']!=q['id']]
    check('question-before-corresponding-answer:'+q['id'],qpos<apos and not any(qpos<x<apos for x in nexts))
check('authority-visible-in-body',all(s in body for s in ['tutorial-written','nonofficial','Authority.']))
coverage=read('coverage.json');native=read('native-source-pages.json');native_tex=(P/'native-source-pages.tex').read_text()
expected_pages={(src,i+1) for src,pages in raw.items() for i in range(len(pages))}
check('coverage-all-40-unique-pages',len(coverage['pages'])==40 and {(x['source'],x['physical_page']) for x in coverage['pages']}==expected_pages)
check('native-all-40-source-blocks',len(re.findall(r'^% SOURCEPAGE ',native_tex,re.M))==40 and len(native)==40)
check('all-render-review-sheets-exist',all((R/x['render_review']).exists() for x in coverage['pages']))
check('physical-vs-printed-final-slide',coverage['pages'][-1]['physical_page']==38 and coverage['pages'][-1]['printed_page']==39)
# All native diagram dependencies and text-free genuine artwork.
figs=read('figure-provenance.json');check('seven-genuine-diagram-assets',len(figs)==7)
for f in figs:
    art=R/f['asset'];d=fitz.open(art)
    check('figure-hash:'+f['id'],digest(art)==f['sha256'])
    check('figure-no-text:'+f['id'],len(d)==1 and not d[0].get_text().strip())
    check('figure-has-original-vector-paths:'+f['id'],len(d[0].get_drawings())>3)
    page=docs[f['source']][f['physical_page']-1];b=f['crop_pdf_points']
    check('figure-not-full-page:'+f['id'],(b[2]-b[0])*(b[3]-b[1]) < .65*page.rect.width*page.rect.height)
    check('native-label-overlay:'+f['id'],(R/f['native_label_file']).exists() and r'\put' in (R/f['native_label_file']).read_text())
# Resolve all author fragments rather than checking only top-level body.
visited=set()
def walk(path):
    if path in visited:return ''
    visited.add(path);s=path.read_text()
    for rel in re.findall(r'\\input\{([^}]+)\}',s):
        dest=R/rel; check('input-exists:'+rel,dest.is_file())
        if dest.is_file():s+='\n'+walk(dest)
    return s
expanded=walk(P/'body.tex'); walk(P/'native-source-pages.tex')
for path in sorted(visited):
    # Static integrity is supplemental, not a replacement for compiling.
    txt=re.sub(r'(?<!\\)%[^\n]*','',path.read_text())
    level=0;valid=True
    for brace in re.findall(r'(?<!\\)[{}]',txt):
        level+=1 if brace=='{' else -1
        if level<0:valid=False
    check('balanced-native-braces:'+path.name,valid and level==0)
    stack=[];valid=True
    for op,env in re.findall(r'\\(begin|end)\{([^}]+)\}',txt):
        if op=='begin':stack.append(env)
        elif not stack or stack.pop()!=env:valid=False
    check('balanced-native-environments:'+path.name,valid and not stack)
allowed={f['asset'] for f in figs}
images=set()
for path in visited:
    images.update(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',path.read_text()))
check('only-approved-genuine-images',images==allowed,sorted(images))
# Independent native fidelity: source numerical tokens retained on each page; no execution of examples.
number_details=[]
word_details=[]
for record in native:
    src=record['source'];n=record['physical_page'];st=raw[src][n-1]
    if src==S:st=re.sub(r'Imperial Business School\nMicroeconomics 2\n\d+\s*$','',st)
    else:st=re.sub(r'\n[12]\s*$','',st)
    et=record['tex_block']
    for rel in re.findall(r'\\input\{([^}]+)\}',et):et+='\n'+(R/rel).read_text()
    # Native enumerate represents the source's printed step numbers implicitly.
    if r'\begin{enumerate}' in et:
        et+=' '+' '.join(str(i) for i in range(1,et.count(r'\item')+1))
    # Only genuine numerical source tokens; p/y indices and native labels are covered structurally below.
    nums=set(re.findall(r'(?<![A-Za-z])\d+(?:\.\d+)?(?![A-Za-z])',st))
    missing=sorted(x for x in nums if x not in et)
    number_details.append({'page':record['id'],'source_numbers':sorted(nums),'missing':missing})
    source_words=set(re.findall(r'[A-Za-z]{3,}',st.lower()))
    # PDF text joins derivative d and subscripted P_D as dPD; join that
    # same mathematical token natively, rather than misclassifying it as prose.
    word_text=et.replace('dP_D','dPD')
    native_words=set(re.findall(r'[A-Za-z]{3,}',word_text.lower()))
    word_details.append({'page':record['id'],'source_word_types':len(source_words),'missing':sorted(source_words-native_words)})
check('native-page-numerical-fidelity',all(not x['missing'] for x in number_details),number_details)
check('native-page-English-word-coverage',all(not x['missing'] for x in word_details),word_details)
# Structural formula checks against manually specified economic expressions.
required=[r'\max_{y\geq0}',r"\frac{D'(p)p}{D(p)}",r'\frac\delta{\delta-1}',r'\frac{p-c\'(y)}p',r'\int_0^{y^*}',r'\int_{p^*}^{\infty}',r'\int_0^{p^*}',r'\sigma\delta',r'(2/3)^{3/7}',r'\frac{175}{9}']
# The literal Lerner token contains an apostrophe and is specified separately for clarity.
required[3]=r"\frac{p-c'(y)}p"
check('complete-native-math-structure',all(x in body for x in required),[x for x in required if x not in body])
check('markup-table-preserved',all(s in body for s in ['1.5&2&3&4&5&6&11','3.00&2.00&1.50&1.33&1.25&1.20&1.10','200\\%&100\\%&50\\%&33\\%&25\\%&20\\%&10\\%']))
# Numerical verification is independently implemented using integration/search, not imported builder results.
def simpson(f,a,b,n=20000):
    h=(b-a)/n
    return h/3*(f(a)+f(b)+4*sum(f(a+(2*i-1)*h) for i in range(1,n//2+1))+2*sum(f(a+2*i*h) for i in range(1,n//2)))
def close(a,b,tol=1e-8):return abs(a-b)<tol
math_results={}
# Restaurant optimum via finite-difference first-order derivative of profit in y.
D=lambda p:30*(p/5)**-3
PD=lambda y:5*(y/30)**(-1/3)
yc=D(7.5);profit=lambda y:PD(y)*y-5*y
h=1e-4;der=(profit(yc+h)-profit(yc-h))/(2*h)
check('restaurant-constant-MC-FOC',abs(der)<1e-7,der)
check('restaurant-optimum-beats-neighbours',all(profit(yc)>profit(yc*f) for f in [.01,.1,.5,.99,1.01,2,4,10]))
dwl_c=simpson(lambda y:PD(y)-5,yc,30)
check('constant-MC-DWL-numerical-vs-exact',close(dwl_c,175/9),dwl_c)
# Bisection, independent of the closed form for the upward-cost optimum.
a,b=1.,30.
for _ in range(100):
    mid=(a+b)/2;mr=PD(mid)*(1-1/3);mc=5*(mid/30)**2
    if mr>mc:a=mid
    else:b=mid
yv=(a+b)/2; pv=PD(yv);mcv=5*(yv/30)**2
check('variable-MC-markup',close(pv/mcv,1.5))
check('variable-MC-y-closed-form',close(yv,30*(2/3)**(3/7)))
dwl_v=simpson(lambda y:PD(y)-5*(y/30)**2,yv,30)
check('variable-MC-DWL-numerical',close(dwl_v,4.299496676027875),dwl_v)
approx=Fraction(5*30,2)*Fraction(1,2)*3/Fraction(7,2)*Fraction(1,2)**2
check('tutorial-DWL-unrounded-arithmetic',approx==Fraction(225,28),str(approx))
delta=-math.log(.7)/math.log(1.1);sigma=math.log(1.05)/math.log(1.1)
check('finite-percentage-vs-local-warning',not close(1.1**-3,.7) and 'not' in body and 'finite' in body)
math_results['restaurant']={'delta_exact_if_30pct_exact':delta,'sigma_exact_if_5pct_exact':sigma,'price_exact_delta':5*delta/(delta-1),'price_tutorial_approx_delta':7.5,'tutorial_DWL_approx':float(approx),'constant_MC_yM':yc,'constant_MC_exact_DWL':dwl_c,'variable_MC_yM':yv,'variable_MC_price':pv,'variable_MC_at_optimum':mcv,'variable_MC_exact_DWL':dwl_v}
# Park CS by independent variable transform x=1/p, so integral from p0 to infinity is finite.
Q=lambda p:200*(p/12.5)**-5
A=200*12.5**5
cs=lambda p:simpson(lambda x:A*x**3,0,1/p)
check('park-CS-625',close(cs(12.5),625))
check('park-profit-500',close((12.5-10)*Q(12.5),500))
check('park-CS-at-MC',close(cs(10),1525.87890625))
Pi=lambda p:(p-10)*Q(p)+cs(p)
check('park-two-part-optimum',all(Pi(10)>Pi(p) for p in [5,8,9,9.99,10.01,11,12.5,20]))
math_results['theme_park']={'price':12.5,'ride_only_profit':500,'entry_revenue_at_original_price':cs(12.5),'profit_with_original_ride_price':Pi(12.5),'efficient_rides':Q(10),'entry_revenue_at_MC':cs(10),'per_person_fee':'aggregate revenue / unspecified N'}
# Insurance optimal prices via exhaustive threshold enumeration, not claimed source solutions.
def best_single(values):
    candidates=[(p,p*sum(v>=p for v in values)) for p in sorted(set([0]+values))]
    return max(candidates,key=lambda x:x[1])
orig=[(100,80),(60,60)];changed=[(100,80),(60,90)]
math_results['insurance']={}
for name,vals,expected_sep,expected_bundle in [('original',orig,240,240),('changed',changed,280,300)]:
    c=best_single([v[0] for v in vals]);h=best_single([v[1] for v in vals]);bu=best_single([sum(v) for v in vals])
    check('insurance-'+name,c[1]+h[1]==expected_sep and bu[1]==expected_bundle)
    math_results['insurance'][name]={'car_price':c[0],'home_price':h[0],'separate_profit':c[1]+h[1],'bundle_price':bu[0],'bundle_profit':bu[1]}
# Environment/source limitations remain honest, not papered over by successful native checks.
deps=[]
for path in sorted(visited|{P/'practice-pairing.json',P/'coverage.json',P/'question-ledger.json',P/'figure-provenance.json'}):
    deps.append({'path':str(path.relative_to(R)),'sha256':digest(path)})
(P/'dependency-hashes.json').write_text(json.dumps(deps,indent=2)+'\n')
result={'scope':'Week 1 tutorial; no later source read; no network; no teaching code executed','status':'passed' if all(x['passed'] for x in checks) else 'failed','check_count':len(checks),'passed_count':sum(x['passed'] for x in checks),'failed_count':sum(not x['passed'] for x in checks),'checks':checks,'mathematics':math_results,'coverage':{'source_physical_pages':40,'native_source_blocks':40,'complete_practice_pairs':5,'stable_ledger_entries':13,'original_diagram_assets':7},'final_pdf_verification':{'performed':False,'reason':'Parent owns six final PDFs; no TeX compiler found locally. Native/artifact checks are not a claim of final-PDF selectable-text or visual verification.'},'limitations':['Native numerical and structural fidelity checks do not prove every theorem or pixel-identical reconstruction.','All source renders were inspected as contact sheets alongside complete extracted text; parent must inspect final rendered notes.','Official standalone PS1 solutions are deferred behind Week 3 permission.']}
(P/'verification-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['status','check_count','passed_count','failed_count','coverage']},indent=2))
for x in checks:
    if not x['passed']:print('FAILED',x['name'],x['detail'])
raise SystemExit(0 if result['status']=='passed' else 1)
