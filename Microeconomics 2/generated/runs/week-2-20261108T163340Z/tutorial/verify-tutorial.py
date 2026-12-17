"""Independent checks, authored separately from the note/asset builders.
Only performs local mathematical calculations and reads authorised files.
Never executes downloaded teaching code or reads deferred Week 3 sources.
"""
from pathlib import Path
import json,math,re,hashlib,unicodedata,sys
from fractions import Fraction
import pymupdf as fitz
T=Path(__file__).resolve().parent;R=T.parent
checks=[]
def check(name,ok,details=None):
 checks.append({'name':name,'passed':bool(ok),'details':details})
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):
 s=unicodedata.normalize('NFKC',s).replace('’',"'").replace('‘',"'").replace('ﬁ','fi').replace('ﬂ','fl')
 s=re.sub(r'(?<=[A-Za-z])-\s+(?=[a-z])','',s)
 return re.sub(r'\s+','',s).replace('−','-')
def texplain(s):
 s=re.sub(r'\\textbf\{([^{}]*)\}',r'\1',s)
 return s.replace(r'\%','%').replace(r'\&','&').replace(r'\$','$')
body=(T/'body.tex').read_text();pair=json.loads((T/'practice-pairing.json').read_text());cov=json.loads((T/'coverage.json').read_text());figs=json.loads((T/'figure-provenance.json').read_text());assembly=json.loads((T/'assembly-ledger.json').read_text())
source=fitz.open(R/'snapshot/source/tutorials/2026-10-15_02/tutorial 2 slides.pdf')
check('source-page accounting',len(source)==36 and [p['physical_page'] for p in cov['pages']]==list(range(1,37)))
check('source text/render review recorded',all(p['actual_text_read'] and p['actual_render_inspected'] for p in cov['pages']))
check('actual numbered exercise count',pair['counts']['numbered_problem_blocks']==2 and pair['counts']['numbered_subparts_supplied']==5)
check('pairing count and unique IDs',len(pair['pairs'])==6 and len({p['id'] for p in pair['pairs']})==6)
check('native fragment no preamble or section',not re.search(r'\\(?:documentclass|usepackage|begin\{document\}|section\{)',body))
record=(T/'native-source-pages.tex').read_text()
check('all 36 native source-page labels ordered',re.findall(r'\\label\{T2-P(\d+)\}',record)==[f'{n:03}' for n in range(1,37)])
# Every transcluded path is allowed and real; no page screenshots are used.
visited=set();inputs=[];images=[]
def walk(p):
 if p in visited:return
 visited.add(p);s=p.read_text()
 for kind,arg in re.findall(r'\\(input|includegraphics)(?:\[[^]]*\])?\{([^}]+)\}',s):
  q=R/arg
  check('dependency exists: '+arg,q.is_file())
  check('dependency within tutorial: '+arg,q.resolve().is_relative_to(T.resolve()))
  if kind=='input':inputs.append(arg);walk(q)
  else:images.append(arg)
walk(T/'body.tex')
allowed={f['artwork'] for f in figs}
check('only original-artwork assets embedded',set(images)==allowed and all(x.endswith('-art.pdf') for x in images))
check('no raster source-page screenshots in body',not re.search(r'includegraphics[^\n]*(?:png|jpg|source-renders)',body))
for f in figs:
 p=R/f['artwork'];d=fitz.open(p)
 check('artwork text removed '+f['id'],not d[0].get_text().strip() and bool(d[0].get_drawings()))
 check('artwork hash '+f['id'],sha(p)==f['sha256'])
 check('native-label overlay '+f['id'],'\\fontspec{Nimbus Sans}' in (R/f['native_labels']).read_text())
for dep in assembly['dependencies']:
 p=Path(dep['path']);check('frozen dependency hash '+p.name,sha(p)==dep['sha256'])
check('deferred Week 3 remains marked unread',assembly['future_mega']['deferred']['read'] is False and assembly['future_mega']['deferred']['status']=='deferred_permission_gate')
for p in pair['pairs']:
 anchor=r'\label{'+p['answer_anchor']+'}'
 check('answer anchor '+p['id'],anchor in body)
 if p.get('question_tex'):
  q=(R/p['question_tex']).read_text()
  check('exact complete question transcription '+p['id'],norm(texplain(q))==norm(p['complete_question']))
  check('complete question before its answer '+p['id'],body.index('\\input{'+p['question_tex']+'}')<body.index(anchor))
# Independently recompute numerical examples and verify identities numerically.
check('markup restaurant exact',Fraction(3,2)*5==Fraction(15,2))
check('markup theme park exact',Fraction(5,4)*10==Fraction(25,2))
approx=Fraction(150)*Fraction(1,2)*Fraction(3,2)/Fraction(7,2)*Fraction(1,4)
check('supplied DWL arithmetic',approx==Fraction(225,28),float(approx))
delta=-math.log(.7)/math.log(1.1);price=5*delta/(delta-1)
check('finite-change elasticity correction',abs(delta-3.7423)<.0001 and abs(price-6.8233)<.0001,{'delta':delta,'price':price})
def derivative(f,x):
 h=1e-4*max(1,abs(x))
 return (-f(x+2*h)+8*f(x+h)-8*f(x-h)+f(x-2*h))/(12*h)
for delta in [1.2,2,3,5,11]:
 for p in [.5,2,7.5,20]:
  D=lambda q:2.7*q**(-delta)
  actual=-derivative(D,p)*p/D(p)
  check(f'constant-elasticity differential delta={delta},p={p}',abs(actual-delta)<1e-7)
 # Revenue derivative independently, inverse demand from a different normalisation.
 y=4.5;P=lambda q:(2.7/q)**(1/delta)
 mr=derivative(lambda q:q*P(q),y)
 check(f'marginal revenue identity delta={delta}',abs(mr-P(y)*(1-1/delta))<1e-7)
def simpson(f,a,b,n=20000):
 h=(b-a)/n
 return h/3*(f(a)+f(b)+4*sum(f(a+(2*k-1)*h) for k in range(1,n//2+1))+2*sum(f(a+2*k*h) for k in range(1,n//2)))
y0=80/9;u0=(2/3)**(3/7)
loss_const=simpson(lambda y:5*(y/30)**(-1/3)-5,y0,30)
loss_up=simpson(lambda y:5*(y/30)**(-1/3)-5*(y/30)**2,30*u0,30)
check('constant-cost DWL independent quadrature',abs(loss_const-175/9)<1e-8,loss_const)
check('upward-cost DWL independent quadrature',abs(loss_up-4.2995)<.0001,loss_up)
check('upward-cost optimality',abs(5*(u0**(-1/3))*2/3-5*u0*u0)<1e-12,{'quantity':30*u0,'price':5*u0**(-1/3),'MC':5*u0*u0})
# Map semi-infinite CS integral to z=1/p, with delta=3.
cs=simpson(lambda z:3750*z,0,1/5)
ps=simpson(lambda p:(30/(5**.5))*p**.5,0,5)
check('CS independently integrated',abs(cs-75)<1e-8,cs)
check('PS independently integrated',abs(ps-100)<.0001,ps)
# Path-specific d-separation checks, including collider descendants.
def active(path,edges,control):
 descendants={x:set() for e in edges for x in e}
 for _ in range(len(descendants)):
  for a,b in edges: descendants[a]|={b}|descendants[b]
 for i,node in enumerate(path[1:-1],1):
  collider=(path[i-1],node) in edges and (path[i+1],node) in edges
  if collider and not ({node}|descendants[node])&set(control):return False
  if not collider and node in control:return False
 return True
edges={('Popular','Stocked'),('Stocked','Badge'),('Popular','Sales'),('Badge','Sales')}
back=['Badge','Stocked','Popular','Sales']
check('badge backdoor open',active(back,edges,set()))
check('popularity adjustment closes displayed path',not active(back,edges,{'Popular'}))
coll={('Smoke','Low'),('Defect','Low'),('Defect','Death'),('Low','Death'),('Low','Followup')}
p=['Smoke','Low','Defect','Death']
check('collider route blocked without control',not active(p,coll,set()))
check('conditioning collider opens route',active(p,coll,{'Low'}))
check('conditioning collider descendant opens route',active(p,coll,{'Followup'}))
med={('Price','Consumption'),('Consumption','Health')}
check('mediator control blocks total-effect path',not active(['Price','Consumption','Health'],med,{'Consumption'}))
# Final PDF selectable content, warning gate and physical-page anchors.
pdf=fitz.open(T/'validation.pdf');text='\n'.join(p.get_text(sort=True) for p in pdf)
check('compiled output substantial native text',len(text)>25000 and len(pdf)>5,{'pages':len(pdf),'characters':len(text)})
for p in pair['pairs'][:2]:
 check('complete question selectable in PDF '+p['id'],norm(p['complete_question']) in norm(text))
for token in ['Killian','who is jk rowling','Stocked','Popular','Late lorry','Low birth','Infant','Tech firm']:
 check('native diagram label selectable '+token,norm(token) in norm(text))
check('no raster images in final PDF',sum(len(p.get_images()) for p in pdf)==0)
log=(T/'validation.log').read_text()
check('no overfull boxes','Overfull \\hbox' not in log and 'Overfull \\vbox' not in log)
check('no missing glyphs','Missing character:' not in log)
check('no undefined references','undefined references' not in log.lower())
audit=fitz.open(T/'validation-native.pdf');atext='\n'.join(p.get_text() for p in audit)
for n in range(1,37):
 check(f'native source physical-page heading {n}',norm(f'Physical source page {n}:') in norm(atext))
alog=(T/'validation-native.log').read_text()
check('native audit no missing glyphs','Missing character:' not in alog)
check('native audit no overfull boxes','Overfull \\hbox' not in alog and 'Overfull \\vbox' not in alog)
check('native audit no raster page images',sum(len(p.get_images()) for p in audit)==0)
physical=[]
for gap in json.loads((T/'review-gaps.json').read_text()):
 tokens={'DATE':'day is provisional','ELASTICITY':'Elasticity convention','COST-CONFLICT':'Source-model conflict','BRACKET':'bracket term','ARROW':'arrow shows association','FRONT-DOOR':'informal metaphor','IV':'late lorry','COLLIDER':'descendant'}
 needle=tokens.get(gap['id'])
 physical.append({'review_gap_id':gap['id'],'local_validation_physical_pages':[i+1 for i,p in enumerate(pdf) if needle and norm(needle).lower() in norm(p.get_text()).lower()],'note':'Local validation copy only; parent must refresh exact pages for final six PDFs.'})
(T/'review-page-map.json').write_text(json.dumps(physical,indent=2)+'\n')
result={'status':'passed' if all(c['passed'] for c in checks) else 'failed','passed':sum(c['passed'] for c in checks),'total_checks':len(checks),'checks':checks,'counts':pair['counts'],'dependencies':[{ 'path':str(p.relative_to(R)), 'sha256':sha(p)} for p in sorted(visited|{R/x for x in images})],'local_pdf':{'path':'tutorial/validation.pdf','physical_pages':len(pdf),'sha256':sha(T/'validation.pdf'),'visual_review':'All 17 pages reviewed as contact sheets; corrected diagram crop bounds and removed inadvertently included explanation labels; updated diagrams separately inspected after repair.'},'limitations':['Numeric/differential checks do not prove general theorems.','Final clean/full component and combined PDFs are parent-owned and require integrated validation.','No standalone Week 3 PS1 solutions read.','Exact day remains provisional.','Source artwork PDFs are 1.7; Tectonic emits compatibility notices when output target is 1.5.','Two underfull table-cell boxes remain benign typography warnings.']}
(T/'verification-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':result['status'],'passed':result['passed'],'total':len(checks),'failed':[c for c in checks if not c['passed']],'numeric':{'DWL_approx':float(approx),'DWL_constant_MC':loss_const,'DWL_increasing_MC':loss_up}},ensure_ascii=False,indent=2))
sys.exit(0 if result['status']=='passed' else 1)
