#!/usr/bin/env python3
"""Standard-library verification of coverage, provenance, native body and maths.

This is an executable independent recalculation, not a formal theorem prover.
No source/course code or external service is executed. Writes only lecture/.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
import re
import struct
import sys

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
BASE='source/lectures/2026-10-05_01/'
checks=[]
def check(name, condition, **detail):
    checks.append(dict(name=name,status='pass' if condition else 'fail',**detail))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name): return json.loads((OUT/name).read_text())
def close(x,y,rel=2e-8): return math.isclose(x,y,rel_tol=rel,abs_tol=1e-8)
def simpson(f,a,b,n=8000):
    assert n%2==0
    h=(b-a)/n
    return h/3*(f(a)+f(b)+sum((4 if i%2 else 2)*f(a+i*h) for i in range(1,n)))

coverage=load('coverage.json')
figures=load('figures.json')['figures']
assembly=load('assembly-ledger.json')
body=(OUT/'body.tex').read_text()
for source in coverage['source_inputs']:
    p=ROOT/source['snapshot_path']
    check('source-sha256:'+p.name,p.exists() and sha(p)==source['sha256'])
    if source['line_count'] is not None:
        check('transcript-line-count:'+p.name,len(p.read_text().splitlines())==source['line_count'],actual=len(p.read_text().splitlines()))
for filename,count in [('Lecture 1.pdf',38),('Note 1.pdf',8)]:
    extracted=json.loads((ROOT/'extracted'/(filename+'.json')).read_text())
    entries=[x for x in coverage['pdf_pages'] if x['source']==BASE+filename]
    check('page-extraction-count:'+filename,len(extracted)==count)
    check('one-disposition-every-physical-page:'+filename,sorted(x['physical_page'] for x in entries)==list(range(1,count+1)))
    check('pages-have-inspection-and-rationale:'+filename,all(x['text_inspected'] and x['render_inspected'] and x['rationale'] for x in entries))
line_total=0
for stream,expected in [(1,2179),(2,2221)]:
    source=BASE+f'lecture_transcript_{stream}.txt'
    entries=[x for x in coverage['transcript_ranges'] if x['source']==source]
    counts=Counter(i for x in entries for i in range(x['line_start'],x['line_end']+1))
    check('nonoverlapping-exhaustive-transcript:'+str(stream),set(counts)==set(range(1,expected+1)) and all(n==1 for n in counts.values()),lines=len(counts),ranges=len(entries))
    line_total+=len(counts)
check('total-transcript-lines',line_total==4400,actual=line_total)
labels=re.findall(r'\\label\{([^}]+)\}',body)
check('unique-stable-section-ids',len(labels)==len(set(labels)) and all(x.startswith('micro2-w01-') for x in labels),count=len(labels))
check('assembly-section-id-match',labels==assembly['section_ids']==coverage['sections'])
check('coverage-targets-resolve',all(set(x['section_ids'])<=set(labels) for x in coverage['pdf_pages']+coverage['transcript_ranges']))
check('fragment-no-preamble-or-event-section',not re.search(r'\\(?:documentclass|usepackage|begin\{document\}|section\b)',body))
check('no-placeholder-tokens',not re.search(r'\b(?:TODO|TBD|FIXME|SKILL_PRUNED)\b|\[insert',body))
check('no-image-page-reproduction',all('figures/' in x for x in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)))
# TeX-aware brace and environment scan, skipping escaped braces and comments.
text=re.sub(r'(?<!\\)%[^\n]*','',body)
depth=0; min_depth=0; i=0
while i<len(text):
    if text[i]=='\\' and i+1<len(text) and text[i+1] in '{}%': i+=2; continue
    if text[i]=='{': depth+=1
    if text[i]=='}': depth-=1; min_depth=min(min_depth,depth)
    i+=1
check('balanced-tex-braces',depth==0 and min_depth>=0)
stack=[]; env_ok=True
for kind,name in re.findall(r'\\(begin|end)\{([^}]+)\}',text):
    if kind=='begin': stack.append(name)
    elif not stack or stack.pop()!=name: env_ok=False
check('balanced-tex-environments',env_ok and not stack)
# Exact source paths are validated, not repaired or normalised.
citations=re.findall(r'\\sourcecite\{\\nolinkurl\{([^}]+)\}\}\{([^}]+)\}',body)
for k,(source,locator) in enumerate(citations,1):
    valid=source.startswith(BASE) and (ROOT/'snapshot'/source).exists()
    if source.endswith('.pdf'):
        valid=valid and 'physical' in locator and bool(re.search(r'\d',locator))
    else:
        nums=[int(v) for v in re.findall(r'\d+',locator)]
        n=len((ROOT/'snapshot'/source).read_text().splitlines())
        valid=valid and 'lines' in locator and nums and all(1<=v<=n for v in nums)
    check('exact-citation:'+str(k),bool(valid),source=source,locator=locator)
check('source-citation-count',len(citations)>=30,actual=len(citations))
for fig in figures:
    p=ROOT/fig['asset']; data=p.read_bytes()
    w,h=struct.unpack('>II',data[16:24])
    check('figure-hash:'+p.name,sha(p)==fig['sha256'])
    check('figure-source-hash:'+p.name,sha(ROOT/'snapshot'/fig['source'])==fig['source_sha256'])
    x0,y0,x1,y1=fig['crop_pdf_points']; px0,py0,px1,py1=fig['source_page_pdf_points']
    check('genuine-crop-not-whole-slide:'+p.name,x0>=px0 and y0>=py0 and x1<=px1 and y1<=py1 and (x1-x0)*(y1-y0)<.45*(px1-px0)*(py1-py0),pixel_size=[w,h])
    check('figure-reference-resolves:'+p.name,body.count('{'+fig['asset']+'}')==1)
    pos=body.index('{'+fig['asset']+'}')
    left=body.rfind('\\begin{minipage}',0,pos); right=body.find('\\end{minipage}',pos)
    check('figure-caption-citation-unit:'+p.name,left>=0 and right>pos and '\\sourcecite' in body[pos:right])
# Mandatory clean-edition mathematical restrictions/corrections must remain outside provenance.
required=[r'\delta>1',r'\sigma>0',r'\max_{y\geq0}',r'\max_{0\leq y\leq\bar y}',r'\int_{p^*}^{\infty}',r'\frac{p^*y^*}{\delta-1}',r'\frac{p^*y^*}{1+\sigma}',r'PS-F',r'product rule',r'Finite-change qualification',r'Legal qualification']
for token in required: check('required-native-content:'+token,token in body)
check('deferred-topics-explicit',len(coverage['deferred_sources'])==3 and all(x['target_week']==2 and x['status']=='awaiting-week-2-permission' for x in coverage['deferred_sources']))
check('no-premature-note1-pricing-proof',not any(x in body for x in [r'\mu=\frac{\delta}{\delta-1}',r'CS^{\prime}',r'(\mu-1)^2']))
check('assembly-body-digest',sha(OUT/'body.tex')==assembly['body_sha256'])

math_results=[]
for d,s,delta,sigma in [(10,2,1.25,.5),(250,3,1.5,1),(18,7,2,2),(400,1,3,3),(4,9,6,.75),(1,1,2.5,4)]:
    p=(d/s)**(1/(delta+sigma)); y=d*p**(-delta)
    check('equilibrium-demand-supply:'+str(delta),close(y,s*p**sigma))
    k=max(8.0,4*delta/(delta-1))
    # Integrate inverse demand and inverse supply with a smoothing substitution
    # y(t)=y*t**k. This independent area calculation does not use price integrals.
    gross=simpson(lambda t: 0.0 if t==0 else d**(1/delta)*y**(1-1/delta)*k*t**(k*(1-1/delta)-1),0,1)
    cost=simpson(lambda t: 0.0 if t==0 else s**(-1/sigma)*y**(1+1/sigma)*k*t**(k*(1+1/sigma)-1),0,1)
    cs=gross-p*y; ps=p*y-cost
    check('inverse-area-CS:'+str(delta),close(cs,p*y/(delta-1),rel=1e-7))
    check('inverse-area-PS:'+str(delta),close(ps,p*y/(1+sigma),rel=1e-7))
    eps=1e-5*p
    numerical_derivative=(d*(p+eps)**(-delta)-d*(p-eps)**(-delta))/(2*eps)
    check('demand-elasticity-finite-difference:'+str(delta),close(-numerical_derivative*p/y,delta))
    supply_derivative=(s*(p+eps)**sigma-s*(p-eps)**sigma)/(2*eps)
    check('supply-elasticity-finite-difference:'+str(delta),close(supply_derivative*p/y,sigma))
    math_results.append(dict(d=d,s=s,delta=delta,sigma=sigma,p=p,y=y,cs_numerical=cs,cs_formula=p*y/(delta-1),ps_numerical=ps,ps_formula=p*y/(1+sigma)))
# Test dimensionless elasticity under unit rescaling, using numerical derivatives.
p=3.0; d=20; delta=1.7
for a,b in [(2,1.609344),(.8,1000),(100,0.001)]:
    f=lambda pp: b*d*(pp/a)**(-delta)
    pp=a*p; h=pp*1e-5
    e=-(f(pp+h)-f(pp-h))/(2*h)*pp/f(pp)
    check('unit-invariance:'+str((a,b)),close(e,delta))
fall=1-1.2**(-1.5)
check('spoken-elasticity-first-order',Fraction(3,2)*Fraction(20,100)==Fraction(30,100))
check('finite-elasticity-example-rounding',round(100*fall,2)==23.93,exact_percent=100*fall)
check('economic-profit-second-stream',40000-30000-50000==-40000)
check('economic-profit-first-stream-normalised',50-30-50==-30)
# Competition with increasing MC, and uniform-price linear monopoly; compare a grid.
a,b,m,k,F=100.0,2.0,10.0,1.0,7.0
cost=lambda y:F+m*y+.5*k*y*y
revenue=lambda y:(a-b*y)*y
ym=(a-m)/(2*b+k)
yc=(40-m)/k
profit=lambda y:revenue(y)-cost(y)
check('linear-monopoly-MR=MC',close(a-2*b*ym,m+k*ym))
check('linear-monopoly-global-grid',all(profit(ym)>=profit(j*(a/b)/10000)-1e-9 for j in range(10001)))
h=1e-4
check('MR-product-rule-finite-difference',close((revenue(ym+h)-revenue(ym-h))/(2*h),a-2*b*ym))
check('competitive-FOC-with-positive-profit',close(40,m+k*yc) and 40*yc-cost(yc)>0)
ps=(a-b*ym)*ym-simpson(lambda t:m+k*t,0,ym)
check('producer-surplus-minus-fixed-cost',close(ps-F,profit(ym)))
wedge=((a-b*ym)-(m+k*ym))*ym
inframarginal=(m+k*ym)*ym-simpson(lambda t:m+k*t,0,ym)
check('monopoly-area-decomposition',close(ps,wedge+inframarginal))
# Source error is recorded for future Week2, NOT taught early in body.
source_example=Fraction(1,2)*10*Fraction(135,8)
check('deferred-note8-source-arithmetic-error',source_example==Fraction(675,8) and float(source_example)!=168.75,correct_result=float(source_example),printed_result=168.75)
check('strict-SOC-not-necessary-counterexample',(-4*0**3)==0 and (-12*0**2)==0 and all(-x**4<=0 for x in [-2,-1,-.1,0,.1,1,2]))
render=load('local-render-results.json') if (OUT/'local-render-results.json').exists() else None
if render:
    check('local-clean-full-compilation',all(x['returncode']==0 and x['pdf_exists'] for x in render['results']))
    check('local-render-no-overflow-or-missing-glyph',all(x['overfull_boxes']==0 and x['missing_glyphs']==0 for x in render['results']))
    check('local-render-current-body',all(x['body_sha256']==sha(OUT/'body.tex') for x in render['results']))
pdf_inspection=load('local-pdf-inspection.json')
check('actual-local-pdf-selectable-clean-and-figure-integrity',pdf_inspection['status']=='passed')
check('actual-local-pdf-checks-current',all(sha(ROOT/x['pdf'])==x['pdf_sha256'] and sha(OUT/'body.tex')==x['body_sha256'] for x in pdf_inspection['results']))
result=dict(status='passed' if all(x['status']=='pass' for x in checks) else 'failed',component='lecture',checks_total=len(checks),checks_passed=sum(x['status']=='pass' for x in checks),checks_failed=sum(x['status']=='fail' for x in checks),counts=dict(pdf_pages=46,lecture_pages=38,note_pages=8,transcript_lines=line_total,transcript_ranges=len(coverage['transcript_ranges']),sections=len(labels),figures=len(figures),citations=len(citations),deferred_topics=3),body_sha256=sha(OUT/'body.tex'),verifier_sha256=sha(Path(__file__)),checks=checks,mathematics=dict(method='Independent finite differences, inverse-curve numerical integration, exact rational arithmetic and global grid check; formal derivations author-reviewed, not machine-proved.',surplus_cases=math_results),limitations=['Page and line accounting cannot establish semantic completeness by itself.','Source renders reviewed as contact sheets, not full-resolution every pixel.','Parent must verify final PDFs after component/master assembly.','Folder-derived teaching date is provisional.','Note1 sections3-5 deliberately deferred pending Week2 permission.'],local_render=render)
(OUT/'verification-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k in ['status','checks_total','checks_passed','checks_failed','counts']}))
if result['checks_failed']:
    print(json.dumps([x for x in checks if x['status']=='fail'],indent=2))
sys.exit(bool(result['checks_failed']))
