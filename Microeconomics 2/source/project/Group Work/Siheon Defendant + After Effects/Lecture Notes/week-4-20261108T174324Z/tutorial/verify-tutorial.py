"""Independent verification; no supplied teaching code is imported or executed."""
from pathlib import Path
from fractions import Fraction as F
import math,json,re,hashlib,unicodedata,itertools
import pymupdf as fitz
T=Path(__file__).resolve().parent; R=T.parent
checks=[]
def check(name,condition,detail=None):
    checks.append({'name':name,'pass':bool(condition),'detail':detail})
    if not condition: print('FAIL',name,detail)
def close(a,b):return abs(float(a)-float(b))<1e-8
def norm(s):
    s=unicodedata.normalize('NFKC',s).replace('−','-').replace('–','-').replace('\u00ad','')
    s=re.sub(r'-\s*\n\s*','',s)
    return re.sub(r'\s+','',s)
def bodytext(pg):
    return '\n'.join(b[4] for b in pg.get_text('blocks') if not (b[1]>pg.rect.height*.8 and re.fullmatch(r'\s*\d+\s*',b[4])))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# Verify native rendered question prose and numbers against original current source.
src=fitz.open(R/'snapshot/source/tutorials/2026-10-29_04/PS3.pdf')
qs=fitz.open(T/'audit-questions.pdf')
s0=bodytext(src[0]); s1=bodytext(src[1]); start1=s0.index('1. Two stars'); start2=s0.index('2. The example')
orig=[s0[start1:start2].strip(),s0[start2:].strip(),s1.strip()]
for k,s in enumerate(orig):
    actual=bodytext(qs[k+4])
    check(f'PS3 Q{k+1} exact native compiled question text',norm(s)==norm(actual),{'source_chars':len(norm(s)),'native_chars':len(norm(actual))})
    if norm(s)!=norm(actual):
        import difflib
        (T/f'question-diff-{k+1}.txt').write_text('\n'.join(difflib.ndiff([norm(s)],[norm(actual)])))
# Reconcile the four prior questions with the current source slides themselves.
slides=fitz.open(R/'snapshot/source/tutorials/2026-10-29_04/Tutorial 4 - slides.pdf')
def blocks(num,indices):
    bs=slides[num-1].get_text('blocks')
    return '\n'.join(bs[i][4] for i in indices)
slide_questions=[blocks(4,[1]),blocks(16,[1]),'\n'.join([blocks(19,[1,2,3,4,5]),blocks(20,[0]),blocks(22,[0]),blocks(24,[0,1]),blocks(26,[0]),blocks(28,[0]),blocks(30,[0])]),'\n'.join([blocks(33,[1,2]),blocks(34,[1]),blocks(35,[1]),blocks(37,[1])])]
for i,source_question in enumerate(slide_questions):
    check(f'current tutorial question {i+1} exact native transcription',norm(source_question)==norm(bodytext(qs[i])))
# Prior question reuse is byte exact and explicitly declared.
prior=R.parent/'week-3-20261108T170934Z'/'tutorial'
for id in ['PS2-DE-Q2','PS2-DE-Q3','PS2-DE-Q4','PS2-GT-Q1']:
    check(id+' unchanged preceding reference question',sha(T/f'question-{id}.tex')==sha(prior/f'question-{id}.tex'))
# Finite two-state independent shocks: covariance and population OLS from raw equilibria.
def covariance(xs,ys):
    mx=sum(xs)/len(xs);my=sum(ys)/len(ys)
    return sum((x-mx)*(y-my) for x,y in zip(xs,ys))/len(xs)
def ols(x,y):return covariance(x,y)/covariance(x,x)
for A,B in [(F(1),F(3)),(F(0),F(3)),(F(1),F(0)),(F(2),F(1))]:
    delta=F(4);sigma=F(2)
    sample=[((a-b)/(delta+sigma),(sigma*a+delta*b)/(delta+sigma)) for a,b in itertools.product([-A,A],[-B,B])]
    rs,ys=zip(*sample); Va=A*A; Vb=B*B
    check(f'quantity-on-price slope A={A},B={B}',ols(rs,ys)==(sigma*Va-delta*Vb)/(Va+Vb))
    check(f'price-on-quantity slope A={A},B={B}',ols(ys,rs)==(sigma*Va-delta*Vb)/(sigma*sigma*Va+delta*delta*Vb))
    check(f'demand/supply bias bounds A={A},B={B}',-delta<=ols(rs,ys)<=sigma)
check('markup bound and fixed-MC price ratio',F(4,3)<F(7,4) and F(4,3)/F(7,4)==F(16,21))
check('75 percent markup implied optimal elasticity',F(7,4)/(F(7,4)-1)==F(7,3))
exact_sigma=math.log(1.25)/math.log(1.1)
check('finite-change supply elasticity',close(exact_sigma,2.3412352361))
check('source percentage convention',F(25,10)==F(5,2))
# Restaurant coordination: raw payoff enumeration and independent mixing probabilities.
A=[[2,0],[0,1]]; B=[[1,0],[0,2]]
def pure_ne(A,B):
    return [(i,j) for i in range(2) for j in range(2) if A[i][j]==max(A[k][j] for k in range(2)) and B[i][j]==max(B[i][k] for k in range(2))]
check('restaurant pure NE',pure_ne(A,B)==[(0,0),(1,1)])
a,b=F(2,3),F(1,3)
probs=[a*b,a*(1-b),(1-a)*b,(1-a)*(1-b)]
check('restaurant outcome probabilities',probs==[F(2,9),F(4,9),F(1,9),F(2,9)] and sum(probs)==1)
check('restaurant indifference',2*b==1-b and a==2*(1-a))
check('restaurant expected payoffs',2*probs[0]+probs[3]==F(2,3) and probs[0]+2*probs[3]==F(2,3))
# Doping games; index 0=N,1=S.
D=[[10,0],[14,4]]; E=[[10,14],[0,4]]
check('doping unique NE',pure_ne(D,E)==[(1,1)])
check('doping strict domination',all(D[1][j]>D[0][j] for j in range(2)) and all(E[i][1]>E[i][0] for i in range(2)))
DT=[[10,20],[14,14]]; ET=[[10,-6],[0,-6]]
check('tested-opponent unique NE',pure_ne(DT,ET)==[(1,0)])
check('tested-opponent belief threshold',F(10)+F(10)*F(2,5)==14)
# Cournot exact arithmetic, global numerical own-output optimisation, all three structures.
pc=F(1,2); pC=F(4,7); pM=F(2,3)
QC=2/pC**4; QM=2/pM**4; QP=2/pc**4
qC=QC/2; piC=(pC-pc)*qC; piM=(pM-pc)*QM
check('Cournot FOC and markup',pC*(1-F(1,8))==pc and pC/pc==F(8,7))
check('Cournot exact quantities',QC==F(2401,128) and qC==F(2401,256))
check('Cournot profit and exclusion gain',piC==F(343,512) and piM==F(27,16) and piM-piC==F(521,512))
CS=lambda p:F(2,3)/p**3
check('consumer surplus exact values and ordering',[CS(pM),CS(pC),CS(pc)]==[F(9,4),F(343,96),F(16,3)] and CS(pM)<CS(pC)<CS(pc))
profit=lambda q: ((2/(q+float(qC)))**.25-.5)*q
qsamp=[i*float(qC)/1000 for i in range(20001)]
best=max(qsamp,key=profit)
check('Cournot independent global deviation grid',close(best,qC) and profit(best)>=max(profit(q) for q in qsamp)-1e-10,{'grid_points':len(qsamp),'argmax':best})
# Continuous Bertrand undercut examples and no-max interval.
f=lambda p:(p-1)/p**2
for rival in [1.05,1.5,2.0]:
    vals=[f(rival-(rival-1)/(10**k)) for k in range(1,8)]
    check(f'Bertrand strict improving undercuts r={rival}',all(x<y for x,y in zip(vals,vals[1:])) and vals[-1]>f(rival)/2)
check('Bertrand monopoly price maximum',all(f(2)>=f(i/100) for i in range(1,1001)))
# Convex-cost exact symbolic inequality and exhaustive numerical deviations at interval points.
pin=lambda p,n:1/(n*p)-1/(n*n*p**4)
g=lambda p:1/p-1/p**4
convex=[]
for n in [2,4]:
    lo=(1/n)**(1/3);hi=((n+1)/n)**(1/3)
    for alpha in [0,.1,.5,.9,1]:
        p=lo+(hi-lo)*alpha; base=pin(p,n)
        deviation_profits=[g(p*k/10001) for k in range(1,10001)]+[0]
        check(f'convex n={n},interval fraction={alpha}: 10000 undercuts and exit',base+1e-10>=max(deviation_profits))
    check(f'convex n={n}: lower bound binding',abs(pin(lo,n))<1e-9)
    check(f'convex n={n}: upper undercut bound binding',abs(pin(hi,n)-g(hi))<1e-9)
    check(f'convex n={n}: below interval loses to exit',pin(lo*.99,n)<0)
    check(f'convex n={n}: above interval profitable undercut',g(hi*1.01*(1-1e-8))>pin(hi*1.01,n))
    convex.append({'n':n,'price_interval':[lo,hi],'MC_selected_price':(2/n)**(1/3),'MC_selected_profit':pin((2/n)**(1/3),n)})
bribe=.5-2**(-5/3)
check('convex conditional MC selection',close(pin(1,2),.25) and close(pin(2**(-1/3),4),2**(-8/3)) and close(bribe,.185019737526))
# Coverage, closed native dependencies, and all local rendered editions.
coverage=json.loads((T/'coverage.json').read_text())
check('44 unique current source pages',len(coverage['pages'])==44 and len({(x['source'],x['physical_page']) for x in coverage['pages']})==44)
ledger=json.loads((T/'question-ledger.json').read_text());check('7 groups and 23 stable question units',len(ledger['questions'])==7 and sum(len(x['units']) for x in ledger['questions'])==23)
inputs=[]; graphics=[];visited=set()
def walk(p):
    p=p.resolve()
    if p in visited:return
    visited.add(p); text=p.read_text()
    for rel in re.findall(r'\\input\{([^}]+)\}',text):
        target=R/rel
        if not target.suffix: target=target.with_suffix('.tex')
        check('input resolves '+rel,target.is_file())
        if target.is_file():inputs.append({'path':str(target),'sha256':sha(target)}); walk(target)
    for rel in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',text):
        target=R/rel; check('graphic resolves '+rel,target.is_file())
        if target.is_file():graphics.append({'path':str(target),'sha256':sha(target)})
walk(T/'body.tex')
for p in (T/'figures').glob('*-art.pdf'):
    d=fitz.open(p)
    check('source artwork contains no text: '+p.name,all(not page.get_text().strip() for page in d))
    check('source artwork remains vector, no raster: '+p.name,all(not page.get_images() for page in d))
for edition in ['clean','full']:
    d=fitz.open(T/f'audit-{edition}.pdf'); text='\n'.join(p.get_text() for p in d); n=norm(text)
    check(edition+' all seven complete questions in rendered notes',all(norm(bodytext(qs[i])) in n for i in range(7)))
    check(edition+' native mixed answer and authority retained','Suppliedtutorial-written' in n and 'Independentpracticeanswer' in n)
    check(edition+' no embedded raster images',sum(len(p.get_images()) for p in d)==0)
    log=(T/f'audit-{edition}.log').read_text()
    check(edition+' no overfull boxes/glyph loss/undefined commands',not any(x in log for x in ['Overfull','Missing character','Undefined control sequence']))
    check(edition+' no font fallback', 'Font shape' not in log and 'Some font shapes' not in log)
    check(edition+' source metadata switching',('source/tutorials/' in text)==(edition=='full'))
    positions=[]
    for q in ledger['questions']:
        needle=norm((T/q['question'].split('/')[-1]).read_text().split('\n')[0].split('.')[0]+'.')
        # Actual locator uses distinctive source opening, never inferred page numbers.
        opening=norm(bodytext(qs[ledger['questions'].index(q)]))[:100]
        pnums=[i+1 for i,p in enumerate(d) if opening in norm(p.get_text())]
        positions.append({'id':q['id'],'physical_question_pages':pnums})
    (T/f'page-map-{edition}.json').write_text(json.dumps(positions,indent=2))
deps={'inputs':inputs,'graphics':graphics,'body_sha256':sha(T/'body.tex'),'external_readonly':[{'path':str(p),'sha256':sha(p)} for p in [R/'snapshot/source/tutorials/2026-10-29_04/PS3.pdf',R/'snapshot/source/tutorials/2026-10-29_04/Tutorial 4 - slides.pdf',prior/'body.tex',prior/'assembly-ledger.json',*[prior/f'question-{id}.tex' for id in ['PS2-DE-Q2','PS2-DE-Q3','PS2-DE-Q4','PS2-GT-Q1']]]], 'builder':{'path':'/home/siheon/projects/module-knowledge/scripts/build-pdf.sh','sha256':sha('/home/siheon/projects/module-knowledge/scripts/build-pdf.sh'),'engine':'Tectonic 0.17.0'},'scope':'All writes restricted to this tutorial directory; no Week5 source access; no external model calls.'}
(T/'dependencies.json').write_text(json.dumps(deps,indent=2))
result={'checks':checks,'total':len(checks),'passed':sum(x['pass'] for x in checks),'failed':sum(not x['pass'] for x in checks),'numerical_results':{'exact_supply_elasticity':exact_sigma,'Cournot_price':float(pC),'Cournot_each_profit':float(piC),'monopoly_profit':float(piM),'exclusion_gain':float(piM-piC),'convex':convex,'convex_conditional_joint_bribe':bribe},'independence':'Authored verifier uses only stdlib and PDF inspection; no supplied teaching code, no imported earlier verifier. Numerical grids supplement the analytic proofs in the notes.'}
(T/'verification-results.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:result[k] for k in ['total','passed','failed','numerical_results']},indent=2))
raise SystemExit(bool(result['failed']))
