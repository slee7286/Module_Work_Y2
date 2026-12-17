from pathlib import Path
import re,json,math,hashlib,unicodedata,itertools,difflib
from fractions import Fraction
import pymupdf as fitz
T=Path(__file__).resolve().parent;R=T.parent;S=R/'snapshot/source/tutorials/2026-10-22_03';W1=R.parent/'week-1-20261108T160556Z'
checks=[]
def check(name,condition,detail=None):
 checks.append({'name':name,'passed':bool(condition),'detail':detail})
def fold(s):
 s=unicodedata.normalize('NFKC',s);s=re.sub(r'(\w)-\s*\n(\w)',r'\1\2',s)
 return re.sub(r'[^\w]+','',s).casefold()
def texplain(s):
 for a,b in [(r'\hat\delta','ˆδ'),(r'\delta','δ'),(r'\sigma','σ'),(r'\mu','µ'),(r'\pi','π'),(r'\log','log'),(r'\times','×'),(r'\pounds','£')]:s=s.replace(a,b)
 s=re.sub(r'\\(?:textbf|textit|mathrm|mathit|mathbf|text|nolinkurl)\s*\{([^{}]*)\}',r'\1',s)
 s=re.sub(r'\\[A-Za-z@]+\*?', '',s);s=s.replace('\\','')
 return s
body=(T/'body.tex').read_text();pairs=json.loads((T/'practice-pairing.json').read_text())['pairs']
check('body is fragment without preamble/top-level section',not re.search(r'\\(?:documentclass|begin\{document\}|section)\b',body))
check('11 unique complete question pairs',len(pairs)==len({p['id']for p in pairs})==11)
check('40 stable subpart/unsplit ids',sum(len(p['subpart_ids'])for p in pairs)==40)
check('all original question inputs occur once',all(body.count('\\input{'+p['question_tex']+'}')==1 for p in pairs))
check('each complete question precedes its answer and next question',all(body.index('\\input{'+p['question_tex']+'}')<body.index('\\label{'+p['answer_anchor']+'}')<(body.index('\\input{'+pairs[i+1]['question_tex']+'}')if i+1<len(pairs)else len(body))for i,p in enumerate(pairs)))
old=json.loads((W1/'tutorial/practice-pairing.json').read_text())['pairs']
check('prior PS1 stable IDs preserved',all(next(p for p in pairs if p['id']==x['id'])['subpart_ids']==x['subpart_ids']for x in old if x['id'].startswith('PS1-')))
for dep in json.loads((T/'dependencies.json').read_text()):check('dependency hash: '+Path(dep['path']).name,hashlib.sha256(Path(dep['path']).read_bytes()).hexdigest()==dep['sha256'])
cov=json.loads((T/'coverage.json').read_text());native=(T/'native-source-pages.tex').read_text()
check('53 current source-page coverage blocks',len(cov['pages'])==53 and native.count('\\label{native:')==53)
check('prior PS1 dependency is explicitly separate',cov['prior_question_dependency_pages_separate']==2)
check('native audit contains no page screenshots',not re.search(r'\\includegraphics',native))
# Independent original-question extraction and token-by-token transcription comparison.
def source_qs(path,sections=False):
 doc=fitz.open(path);raw='\n'.join('\n'.join(p.get_text().splitlines()[:-1])for p in doc)
 if sections:
  raw=raw[raw.index('1. For each'):];a,b=raw.split('\n2\nGame Theory\n');groups=[('DE',a),('GT',b)]
 else:groups=[('',raw[raw.index('1. Suppose'):])]
 out={}
 for group,txt in groups:
  for part in re.split(r'(?m)^(?=[1-4]\. )',txt):
   if part.strip():out[(group,int(part.strip()[0]))]=part
 return out
q1=source_qs(W1/'snapshot/source/tutorials/2026-10-08_01/PS 1.pdf');q2=source_qs(S/'PS2-1.pdf',True)
for p in pairs:
 id=p['id'];tex=(R/p['question_tex']).read_text()
 group=''if id.startswith('PS1')else id.split('-')[1];num=int(id[-1]);src=(q1 if group==''else q2)[group,num]
 # Both source PDF extraction and TeX use the same physical glyph sequence;
 # normalise TeX markup, line-wrap hyphenation, whitespace and punctuation only.
 a,b=fold(src),fold(texplain(tex));check('full native original-question wording/math: '+id,a==b,{'source_characters':len(a),'native_characters':len(b),'difference':None if a==b else list(difflib.ndiff([a],[b]))})
# Independent arithmetic using rational operations and numerical quadrature.
nums={}
nums['DWL_classroom']=float(Fraction(5*30,2)*Fraction(1,2)*3/Fraction(7,2)*Fraction(1,2)**2)
check('classroom DWL exact rational',math.isclose(nums['DWL_classroom'],225/28))
nums['restaurant_exact_elasticity']=-math.log(.7)/math.log(1.1)
nums['restaurant_exact_price']=5*nums['restaurant_exact_elasticity']/(nums['restaurant_exact_elasticity']-1)
check('restaurant finite-change calibration',abs(nums['restaurant_exact_price']-6.8233)<.0001)
# Simpson quadrature on integrable positive intervals, independent of printed antiderivative.
def simpson(f,a,b,n=20000):
 h=(b-a)/n;return h/3*(f(a)+f(b)+4*sum(f(a+(2*k-1)*h)for k in range(1,n//2+1))+2*sum(f(a+2*k*h)for k in range(1,n//2)))
nums['DWL_constant_MC_quadrature']=simpson(lambda y:5*(y/30)**(-1/3)-5,80/9,30)
u=(2/3)**(3/7);nums['DWL_increasing_MC_quadrature']=simpson(lambda y:5*(y/30)**(-1/3)-5*(y/30)**2,30*u,30)
check('constant-MC DWL numerical integration',math.isclose(nums['DWL_constant_MC_quadrature'],175/9,rel_tol=1e-10))
check('upward-MC DWL numerical integration',abs(nums['DWL_increasing_MC_quadrature']-4.2995)<.0001)
nums['park_quantity_at_cost']=float(Fraction(200)*(Fraction(25,2)/10)**5);nums['park_entry_at_cost']=10*nums['park_quantity_at_cost']/4
check('park tariff calibration',nums['park_quantity_at_cost']==610.3515625 and nums['park_entry_at_cost']==1525.87890625 and 2500/4==625)
# Enumerate all relevant deterministic reservation-price candidates.
profit=lambda vals,p:p*sum(v>=p for v in vals)
for title,vals,expected in [('car',[100,60],120),('home',[80,60],120),('bundle',[180,120],240),('new_home',[80,90],160),('new_bundle',[180,150],300)]:check('insurance exhaustive thresholds: '+title,max(profit(vals,p)for p in [0]+vals)==expected)
check('official £160 defect retained and separately corrected','£160' in (T/'official-PS1-Q4.tex').read_text() and '£180' in body and 'Correction --- independent' in body)
nums['supply_exact_log']=math.log(1.25)/math.log(1.1);check('supply exact finite-change elasticity',abs(nums['supply_exact_log']-2.341235)<1e-6)
check('consultant conditional price ratio',Fraction(4,3)/Fraction(7,4)==Fraction(16,21))
# Verify regression slope formulas numerically from independent balanced shocks.
for delta,sigma in [(3,.5),(4,2)]:
 shocks=list(itertools.product([-2,2],[-1,1]));points=[((a-b)/(delta+sigma),(sigma*a+delta*b)/(delta+sigma))for a,b in shocks]
 covar=sum(r*q for r,q in points)/4;vr=sum(r*r for r,q in points)/4;vq=sum(q*q for r,q in points)/4
 check(f'structural regression slopes delta={delta},sigma={sigma}',math.isclose(covar/vr,(sigma*4-delta)/5)and math.isclose(covar/vq,(sigma*4-delta)/(sigma*sigma*4+delta*delta)))
# Pure Nash enumeration from independently constructed payoff matrices.
def ne(A,B):
 return [(i,j)for i in range(len(A))for j in range(len(A[0]))if A[i][j]==max(row[j]for row in A)and B[i][j]==max(B[i])]
check('restaurant pure equilibria',ne([[2,0],[0,1]],[[1,0],[0,2]])==[(0,0),(1,1)])
a,b=Fraction(2,3),Fraction(1,3);check('restaurant mixed indifference',2*b==1-b and a==2*(1-a))
check('baseline effort equilibria',ne([[80,65],[85,20]],[[80,85],[65,20]])==[(0,1),(1,0)])
check('harsh effort equilibrium',ne([[80,30],[50,20]],[[80,50],[30,20]])==[(0,0)])
check('effort welfare and role qualification',(85+65)/2==75 and 80-75==5)
U=[[sum((abs(k-i)<abs(k-j))+.5*(abs(k-i)==abs(k-j))for k in range(1,12))for j in range(1,12)]for i in range(1,12)]
BR={j+1:[i+1 for i in range(11)if U[i][j]==max(row[j]for row in U)]for j in range(11)}
check('beach exhaustive 121-profile best responses',BR=={j:[j+1 if j<6 else j-1 if j>6 else 6]for j in range(1,12)})
check('beach unique Nash equilibrium',ne(U,[list(r)for r in zip(*U)])==[(5,5)])
cost=lambda i,j:sum(min(abs(k-i),abs(k-j))for k in range(1,12))
best=min(cost(i,j)for i in range(1,12)for j in range(1,12));optimisers=[(i,j)for i in range(1,12)for j in range(i,12)if cost(i,j)==best]
check('beach welfare exhaustive 121 location pairs',best==15 and optimisers==[(3,8),(3,9),(4,9)] and cost(6,6)==30)
nums.update({'beach_BR':BR,'beach_social_optima':optimisers,'beach_equilibrium_distance':30,'beach_optimal_distance':best})
# Independent official prose comparison from actual red source spans, not the authored ledger.
red=[]
for pg in fitz.open(S/'PS1 solutions.pdf'):
 for block in pg.get_text('dict')['blocks']:
  for line in block.get('lines',[]):
   for span in line['spans']:
    if span['color']==16711680:red.append(span['text'])
source_red=re.sub(r'(\w)-\s+(\w)',r'\1\2',' '.join(red))
official_tex=' '.join((T/f'official-PS1-Q{i}.tex').read_text()for i in range(1,5))
official_prose=re.sub(r'\\begin\{align\*\}.*?\\end\{align\*\}|\\\[.*?\\\]|\$.*?\$',' ',official_tex,flags=re.S)
official_prose=re.sub(r'\\[A-Za-z]+','',official_prose)
words=lambda s:[w for w in re.findall(r'[A-Za-z]{2,}',s.lower())if w not in {'dwl','cs','ps'}]
check('all official English prose retained from red solution spans',words(source_red)==words(official_prose),{'source_words_checked':len(words(source_red)),'normalisation':'line-wrap hyphenation, punctuation, subpart labels and mathematical DWL/CS/PS symbols excluded; mathematics separately reviewed and checked'})
check('all four actual official inputs occur exactly once',all(body.count(r'\input{tutorial/official-PS1-Q'+str(i)+'.tex}')==1 for i in range(1,5)))
# Compiled native/selectable content, glyphs, provenance editions and every complete question.
pdfs={}
for name in ['validation','validation-clean','validation-native']:
 p=T/f'{name}.pdf';check('compiled PDF exists: '+name,p.exists())
 if not p.exists():continue
 doc=fitz.open(p);txt='\n'.join(pg.get_text()for pg in doc);(T/f'{name}.extracted.txt').write_text(txt);log=(T/f'{name}.log').read_text()
 check('no missing glyphs: '+name,'Missing character:'not in log)
 check('no overfull boxes: '+name,'Overfull \\'not in log)
 check('no source-renders screenshots: '+name,all(not pg.get_images()for pg in doc))
 pdfs[name]={'pages':len(doc),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'overfull_boxes':log.count('Overfull \\'),'missing_glyphs':log.count('Missing character:')}
 if name!='validation-native':
  norm=fold('\n'.join(pg.get_text(clip=fitz.Rect(0,0,pg.rect.width,pg.rect.height-50))for pg in doc))
  for pair in pairs:
   qt=texplain((R/pair['question_tex']).read_text());complete=fold(qt);check('selectable FULL original question '+name+' '+pair['id'],complete in norm)
   qpages=[pg for pg in doc if complete in fold(pg.get_text())]
   check('complete question kept on one physical page '+name+' '+pair['id'],len(qpages)==1)
  orphaned=[]
  for i,pg in enumerate(doc):
   if i and re.search(r'(?:PS1, Question|PS2, (?:Demand Estimation|Game Theory), Question)\s*\d',pg.get_text()) and 'Complete original question'not in pg.get_text():orphaned.append(i+1)
  check('no orphaned question headings: '+name,not orphaned,orphaned)
  check('answer authority visible: '+name,'nonofficial'in norm and 'officialstandaloneanswer'in norm and 'tutorialwrittenanswer'in norm)
  if name.endswith('clean'):check('clean provenance hidden','source/tutorials/'not in txt and 'frozen snapshot'not in txt)
  else:check('full provenance retained','source/tutorials/'in txt)
 else:
  check('all 53 source-page labels selectable',all(fold(p['id'])in fold(txt)for p in cov['pages']))
  narrative_tests=0;narrative_failures=[]
  for j,rec in enumerate(cov['pages']):
   raw=fitz.open(R/'snapshot'/rec['path'])[rec['physical_page']-1].get_text()
   raw=re.sub(r'(\w)-\s*\n(\w)',r'\1\2',raw)
   target=fold(doc[j+1].get_text())
   for line in raw.splitlines():
    if len(re.findall(r'[A-Za-z]{2,}',line))>=6:
     narrative_tests+=1
     if fold(line)not in target:narrative_failures.append({'source':rec['id'],'line':line})
  check('all long source narrative lines selectable on corresponding native page',not narrative_failures,{'tested_source_lines':narrative_tests,'failures':narrative_failures})
# Dependencies and assets are transitive, not just the top-level body digest.
files={str(p.relative_to(T)):hashlib.sha256(p.read_bytes()).hexdigest()for p in T.rglob('*')if p.is_file() and p.suffix in ['.tex','.json','.py','.pdf']and p.name!='verification-results.json'}
result={'status':'passed'if all(c['passed']for c in checks)else'failed','checks':checks,'counts':{'checks':len(checks),'passed':sum(c['passed']for c in checks),'failed':sum(not c['passed']for c in checks),'source_pages':53,'prior_dependency_pages_separate':2,'whole_pairs':11,'stable_subpart_or_unsplit_ids':40},'independent_math_results':nums,'local_validation_PDFs':pdfs,'file_sha256':files,'limitations':['Local validation PDFs only; parent must compile and inspect final six editions and masters.','Symbolic economic assumptions and source authority require the visible manual reasoning, not numerical checks alone.','All source-page rendered contact sheets inspected; compiled visual review is separately recorded, not inferred from these assertions.','No supplied PS2 standalone solution set; six questions answered independently and Q1 by tutorial-written source.']}
(T/'verification-results.json').write_text(json.dumps(result,indent=2));print(json.dumps({'status':result['status'],'counts':result['counts'],'pdfs':pdfs,'failures':[c for c in checks if not c['passed']]},indent=2))
raise SystemExit(0 if result['status']=='passed'else 1)
