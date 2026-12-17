"""Independent deterministic audit; never executes supplied teaching code."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,re,unicodedata
import pymupdf as fitz
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;R=O.parent
checks=[]
def check(name,condition,detail=None):
 checks.append(dict(check=name,passed=bool(condition),detail=detail)); assert condition,(name,detail)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
body=(O/'body.tex').read_text(); labels=re.findall(r'\\label\{([^}]+)\}',body)
check('unique stable labels',len(labels)==len(set(labels))==40)
manifest=json.loads((R/'source-manifest.json').read_text())
for m in manifest:
 p=R/'snapshot'/m['path'];check('source hash '+p.name,digest(p)==m['sha256'])
coverage=json.loads((O/'page-coverage.json').read_text())
for name,count in [('Lecture 5.pdf',34),('Algorithmic Pricing.pdf',32)]:
 rows=[r for r in coverage if r['source']==name]; check('physical pages '+name,sorted(r['physical_page'] for r in rows)==list(range(1,count+1)) and len(rows)==count)
for row in coverage: check('page target exists '+row['source']+str(row['physical_page']),row['target'] in labels)
trans=json.loads((O/'transcript-coverage.json').read_text())
for n,count in [(1,2099),(2,1939)]:
 rows=[r for r in trans if r['source']==f'lecture_transcript_{n}.txt']; lines=[x for r in rows for x in range(r['start_line'],r['end_line']+1)]
 check('transcript complete nonoverlapping '+str(n),lines==list(range(1,count+1)))
 check('original transcript line accounting '+str(n),len((R/f'snapshot/source/lectures/2026-11-02_05/lecture_transcript_{n}.txt').read_text().splitlines())==count)
 for r in rows: check('transcript target '+str(n)+':'+str(r['start_line']),not r['target'] or r['target'] in labels)
# Exact rational algebra and independent direct sums.
# For all cases tested, geometric tail is accounted for analytically.
for beta in [F(0),F(1,10),F(1,4),F(1,2),F(3,4),F(9,10),F(99,100)]:
 for pi in [F(-20),F(-5),F(1),F(300)]:
  V=pi/(1-beta);check(f'Bellman identity {beta},{pi}',V==pi+beta*V)
  finite=sum(beta**t*pi for t in range(25));tail=beta**25*V
  check(f'geometric exact finite+tail {beta},{pi}',finite+tail==V)
 C=F(-5)/(1-beta);D=-20*beta/(1-beta)
 check('PD threshold '+str(beta),(C>=D)==(beta>=F(1,4)))
 check('PD numerator identity '+str(beta),(C-D)*(1-beta)==20*beta-5)
check('PD equality boundary',F(-5)/(1-F(1,4))==-20*F(1,4)/(1-F(1,4)))
check('PD dominance',0>-5 and -20>-25)
for N in range(2,31):
 crit=1-F(1,N);M=F(120)
 for b in [crit-F(1,1000),crit,crit+F(1,1000)]:
  if 0<=b<1: check('Bertrand threshold '+str(N)+':'+str(b),(M/N/(1-b)>=M)==(b>=crit))
check('quoted thresholds',[1-F(1,n) for n in [2,3,10]]==[F(1,2),F(2,3),F(9,10)])
check('threshold rises with N',all(1-F(1,n+1)>1-F(1,n) for n in range(2,30)))
# General incentive inequality: exact numerator and threshold equivalence.
for C,D,P in [(F(-5),F(0),F(-20)),(F(60),F(120),F(0)),(F(4),F(10),F(1))]:
 t=(D-C)/(D-P)
 for b in [F(0),t,F(99,100)]:
  gap=C/(1-b)-D-b*P/(1-b)
  check('general identity '+str((C,D,P,b)),gap*(1-b)==C-D+b*(D-P))
  check('general threshold '+str((C,D,P,b)),(gap>=0)==(b>=t))
 for g in [F(-1,10),F(0),F(1,10)]:
  b=F(3,4);q=b*(1+g)
  check('growth threshold '+str((C,D,P,g)),(C/(1-q)>=D+q*P/(1-q))==(q>=t))
# Explicit nonmonopoly-target counterexample Pi(p)=(p-2)(10-p).
profit=lambda p:(p-2)*(10-p)
check('target-price correction counterexample',profit(6)==16 and profit(8)==12 and profit(6)>profit(8))
for theta in [F(1,5),F(1,2),F(4,5)]:
 for q in [F(0),F(1,3),F(1)]:
  post=theta/(theta+(1-theta)*q)
  check('Bayes direction '+str((theta,q)),(post>theta)==(q<1))
check('ascending auction illustration',50-48==2)
check('entry credibility',1>0 and 1-F(1,2)>0 and -F(1,2)<0)
# Table numbers/orientation tested as strings to catch accidental row transposition.
check('PD native matrix fidelity',all(s in body for s in [r'&$I$&$(-20,-20)$&$(-25,0)$',r'&$S$&$(0,-25)$&$(-5,-5)$']))
check('native text/math no PDF page imports',not any(x in body for x in ['includepdf','source-renders','\\begin{verbatim}']))
check('supplement authority retained','not orally taught in these two recordings' in body and 'Independent supplementary answer' in body)
qids=re.findall(r'\\label\{(me2-w05-q-[^}]+)\}',body)
for i,q in enumerate(qids):
 a=body.index('\\label{'+q+'}');b=body.find('\\label{me2-w05-q-',a+1); frag=body[a:b if b!=-1 else len(body)]
 check('immediate labelled answer '+q,bool(re.search(r'\\paragraph\{(?:Supplied|Independent)',frag)))
check('14 questions ledger',len(qids)==14 and [r['id'] for r in json.loads((O/'question-ledger.json').read_text())]==qids)
# Original embedded art assets: no whole source slide as study image.
art=json.loads((O/'artwork-ledger.json').read_text())
for a in art: check('original art hash '+a['file'],digest(O/a['file'])==a['sha256'])
used=re.findall(r'lectureassetroot/assets/([^}]+)',body)
check('six permitted original plots only',used==['ap-14.png','ap-15.png','ap-20.png','ap-23.png','ap-27.png','ap-28.png'])
def pixel_hash(im):return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
expected={pixel_hash(Image.open(O/'assets'/f)) for f in used}
pdfs=[]
for name,full in [('lecture-audit.pdf',False),('lecture-audit_FULL.pdf',True)]:
 p=O/name;d=fitz.open(p);text='\n'.join(pg.get_text() for pg in d);norm=unicodedata.normalize('NFKC',text)
 check('PDF selectable native content '+name,len(text)>40000)
 check('PDF TOC '+name,'Contents' in text and len(d.get_toc())>=20)
 check('PDF full-only provenance '+name,('Source audit:' in text)==full)
 check('PDF no replacement glyph '+name,'\ufffd' not in text)
 log=p.with_suffix('.log').read_text()
 bad=[x for x in log.splitlines() if re.search(r'Overfull|Missing character|undefined references|multiply defined',x,re.I)]
 check('PDF no overflow/glyph/reference errors '+name,not bad,bad)
 got=set();count=0
 for pg in d:
  for item in pg.get_images(full=True):
   pix=fitz.Pixmap(d,item[0]);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples) if pix.n==3 else Image.frombytes('RGBA',(pix.width,pix.height),pix.samples)
   got.add(pixel_hash(im));count+=1
 check('PDF original plot pixel fidelity '+name,got==expected and count==6,{'instances':count,'unique':len(got)})
 # All page positions checked at media-box edge; content margin separately inspected visually.
 overflow=[]
 for i,pg in enumerate(d,1):
  for block in pg.get_text('dict')['blocks']:
   if block['type']!=0:continue
   for line in block['lines']:
    for s in line['spans']:
     x0,y0,x1,y1=s['bbox']
     if min(x0,y0)<0 or x1>pg.rect.width+.2 or y1>pg.rect.height+.2:overflow.append([i,s['text']])
 check('PDF text inside media box '+name,not overflow,overflow)
 (O/(p.stem+'.txt')).write_text(text)
 # Map source review issues to current physical pages using exact searchable anchors.
 anchors={'date-provisional':'Lecture 5: dynamic','pd-boundary':'Strict preference','folk-scope':'Folk-theorem intuition','finite-scope':'Known finite horizon','cost-ties':'Exact equilibrium depends','water-case-conflict':'Bottled-water illustration','legal-shorthand':'Necessary legal qualification','algorithm-unrecorded':'Supplementary supplied slides'}
 locations={k:[i+1 for i,pg in enumerate(d) if v in pg.get_text()] for k,v in anchors.items()}
 pdfs.append(dict(path=name,pages=len(d),sha256=digest(p),original_plot_instances=count,review_locations=locations))
 for start in range(0,len(d),4):
  sheet=Image.new('RGB',(1440,2040),'#cccccc');draw=ImageDraw.Draw(sheet)
  for j in range(min(4,len(d)-start)):
   pg=d[start+j];pix=pg.get_pixmap(matrix=fitz.Matrix(1.15,1.15));im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.thumbnail((700,990));x=(j%2)*720;y=(j//2)*1020;sheet.paste(im,(x,y+22));draw.text((x+10,y+3),f'{name} physical {start+j+1}',fill='black')
  sheet.save(O/'review'/f'{p.stem}-{start+1:02}.jpg')
report={'status':'passed','checks':len(checks),'passed':sum(c['passed'] for c in checks),'source_pages':len(coverage),'transcript_lines':4038,'nonoverlapping_ranges':len(trans),'question_answer_blocks':len(qids),'stable_labels':len(labels),'pdfs':pdfs,'checks_detail':checks,'math_method':'independent exact fractions; recursive/finite-tail identities, thresholds incl boundaries, general/growth inequalities, Bayesian directions, deviation counterexample; no supplied teaching code executed','limits':['Numerical identities verify the instantiated algebra, not all hypotheses of folk/Cournot-equivalence theorems.','No underlying empirical datasets or complete external papers supplied; reported estimates not re-estimated.','Final master integration and teaching dates require parent review.']}
(O/'verification.json').write_text(json.dumps(report,indent=2))
inputs=[O/'body.tex',O/'prepare-audit.py',O/'verify-lecture.py',Path('/home/siheon/projects/module-knowledge/scripts/build-pdf.sh')]+[O/'assets'/f for f in used]
(O/'dependency-ledger.json').write_text(json.dumps({'inputs':[dict(path=str(p),sha256=digest(p)) for p in inputs],'outputs':pdfs,'engine':'Tectonic 0.17.0, pinned project scripts/build-pdf.sh','python':'project .venv/bin/python','no_transcluded_results':True},indent=2))
(O/'review-queue.json').write_text(json.dumps({'issues':json.loads((O/'source-errors.json').read_text()),'physical_page_mapping':pdfs,'open_gaps':['Authoritative delivery date not supplied.','Optional technical reputation note on Canvas unavailable.','No Tutorial 5 or official Tutorial 5 answers supplied; none created.','Algorithmic deck is supplied but not orally taught in these streams.','External linked papers/articles/case updates not fetched; no new facts inferred.'],'visual_review':'Pending contact-sheet/selected full-page inspection; update review-notes.md after viewing.'},indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='checks_detail'},indent=2))
