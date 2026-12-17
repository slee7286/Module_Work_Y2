"""Term-specific checks on compiled pages, evidence, navigation, numerical examples and code."""
from pathlib import Path as P
from collections import Counter
import re,sys,json,hashlib,subprocess,math,unicodedata
import pymupdf as f
from module_knowledge.sources import check_note_input
r=P(__file__).resolve().parent; g=r.parents[1];b=r/sys.argv[1];wk=r/sys.argv[2];m=g.parent
name='Econometrics_1_Complete';snap=r/'snapshot';exam=snap/'source/exams/ExampleExam2026.pdf';hand=snap/'source/tutorials/Econometrics 1 Tutorial Questions.pdf'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def save(p,d): p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def compact(text):return ''.join(unicodedata.normalize('NFKC',text).split()).replace('∼','~').replace('−','-')
def page(p,n):return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),p,'-'],text=True)
def code(p,n):
 t=page(p,n);t=t[t.index('> library'):];t=t.split('[source/')[0].strip();t=t.split('\n\n\n')[0] if '\n\n\n' in t and ('red' in t.split('\n\n\n')[0] or '3.92' in t.split('\n\n\n')[0]) else t
 lines=t.splitlines();end=next(i for i,s in enumerate(lines) if 'red' in s and 'geom_line' in s or '3.92' in s and 'TimeDummy' in s)
 return compact('\n'.join(lines[:end+1]))
validated=[];stats={};chapter_map={};coverage=[]
ledger=load(r/'source-ledger.json');lineage=load(r/'lineage.json');cited=set()
for k,v in ledger.items():
 check_note_input(P(k),snap);assert sha(snap/k)==v['sha256']==sha(m/v['origin'])
for k,v in lineage.items():
 if 'original' in v:assert sha(m/v['original'])==v['previous_sha256']
for build in (b,wk):
 report=load(build/'build-report.json');assert report['status']=='checks-passed'
 for x in report['inputs']:
  assert not (x['skipped'] or x['uncited_sources'] or x['review_flags']);cited.update(x['cited']);path=P(x['manifest']);assert sha(path)==x['sha256'],path
  for n,h in x['fragments'].items():assert sha(path.parent/n)==h,n
  for source,asset in x['figures'].items():assert sha(P(source))==sha(build/asset)
 for a in report['artifacts']:
  pdf=P(a['pdf']);tex=P(a['tex']);meta=load(P(a['evidence']));assert a['status']=='ok' and not a['issues'] and sha(pdf)==a['sha256'] and sha(tex)==meta['output_sha256']
  assert len(a['anchor_pages'])==len(a['reading_checks']);validated.append(pdf.name)
  with f.open(pdf) as d:
   assert len(d)==a['pages'];toc=d.get_toc();assert all(1<=row[2]<=len(d) for row in toc)
   links=[link for p in d for link in p.get_links() if link['kind'] in (1,4)]
   assert all(0<=link.get('page',-1)<len(d) for link in links),pdf.name
   if not pdf.stem in [name,name+'_FULL']:continue
   full=a['full'];suffix='_FULL' if full else '';tg=[t for t in toc if t[0]==1];assert len(tg)==20
   assert [t[1].split(':')[0] for t in tg]==[s for i in range(1,11) for s in ([f'Lecture {i}',f'Class {i}'] if i<10 else ['Lecture 10'])]+['Example exam 2026']
   old=g/('Econometrics_1_Weeks_1-10'+suffix+'.pdf'); previous=f.open(old)
   older=[[x[1],x[2]] for x in previous.get_toc() if x[0]>=2 and not x[1].startswith('Source key')]
   titles={'Coding Exercise 9.1: Example exam question.':'Coding Exercise 9.1: Logit, marginal effects and holiday demand','Algebraic Exercise 9.1: From coefficients to predicted probabilites.':'Algebraic Exercise 9.1: From coefficients to predicted probabilities.'}
   assert [titles.get(s,s) for s,p in older]==[t[1] for t in toc[:-7]],[(s,p) for s,p in older if titles.get(s,s) not in [t[1] for t in toc]][:6]
   chapter_map[pdf.name]=[{'section':t[1],'prior_physical_page':orig[1],'physical_page':t[2]} for orig,t in zip(older,toc[:-7],strict=True)]
   src=tex.read_text();refs=re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',src);assert all((b/v).is_file() for v in refs);assert '\\VerbatimInput' not in src and '\\input{' not in src
   texts=[' '.join(t.get_text().split()) for t in d]; start=tg[-1][2];c9=tg[-3][2];qpages=[x[2] for x in toc[-6:]];answers=[i+1 for i,t in enumerate(texts) if 'Suggested answer ' in t];assert len(answers)==6
   assert all(q<z<end for q,z,end in zip(qpages,answers,qpages[1:]+[len(d)+1],strict=True))
   assert all('Suggested answer '+str(i) in texts[p-1] for i,p in enumerate(answers,1))
   assert set(qpages).issubset({x.get('page',-1)+1 for x in d[start-1].get_links()})
   graph=next(i+1 for i,t in enumerate(texts) if 'Reading the three layers' in t);assert graph in {l['page']+1 for l in d[-1].get_links() if 'page' in l}
   assert sum('Supplied class solution:' in t for t in texts[c9-1:tg[-2][2]-1])==3
   assert ('[source/' in ''.join(texts))==full
   for source,n,k in [(hand,29,c9+1),(exam,7,qpages[4]+1),(exam,9,qpages[5]+1)]:
    orig=code(source,n);new=code(pdf,k);assert orig==new,(n,k,len(orig),len(new));coverage.append([source.name,n,pdf.name,k,len(orig)])
   for num,qp in enumerate(qpages,1):
    question=page(pdf,qp);parts=[6,5,5,0,5,5][num-1];assert all('('+chr(97+j)+')' in question for j in range(parts)),(num,qp)
    marks=[int(t) for t in re.findall(r'\[(\d+)%\]',compact(question))];assert sum(marks)==(100 if parts else 0),(num,marks)
   stats[pdf.name]=dict(pages=len(d),chapters=len(tg),bookmarks=len(toc),old_headings_retained=len(older),internal_links=len(links),figures=len(refs),class9=c9,graph=graph,exam=start,questions=qpages,answers=answers,sha256=sha(pdf),prior_sha256=sha(old))
assert len(stats)==2 and len(validated)==48
nums=dict(z=.693/.0741,p=math.erfc(.693/.0741/math.sqrt(2)),mean_logit=1/(1+math.exp(-.693)),mean_slope=.972*2/9,logit5=1/(1+math.exp(-4.64+.51*5)),logit20=1/(1+math.exp(-4.64+.51*20)),lpm5=1.18-.08*5,lpm20=1.18-.08*20,earnings=100*math.expm1(.1),poisson_halfwidth=1.96*math.sqrt(2*6.2/250),wave=100*math.expm1(-.132),mundlak=.6792/.1454,between=.6792-.0519)
assert [round(nums[k],n) for k,n in [('z',2),('mean_slope',3),('logit5',4),('logit20',6),('lpm5',2),('lpm20',2),('earnings',2),('poisson_halfwidth',2),('wave',2),('mundlak',3),('between',4)]]==[9.35,.216,.8899,.003834,.78,-.42,10.52,.44,-12.37,4.671,.6273]
for i,j in [(20,2),(24,6),(40,22),(19,1),(60,42)]:assert 18-i+j==0
assert len(cited-set(ledger))==0
save(b/'page-map.json',chapter_map)
result={'books':stats,'verified_artifacts':len(validated),'snapshots':len(ledger),'cited_files':len(cited),'ancillary_snapshot_only':sorted(set(ledger)-cited),'console_checks':coverage,'numeric_checks':nums,'limits':['The printed R output was compared, not re-estimated.','Week 7 handout has no supplied solution. Week 10 is lecture-only.','Earlier notes reused; no fresh full mathematical audit.','Class 9 uses estimates printed in the solutions, not a guessed table from a blank slide.']}
save(b/'verification.json',result);print(json.dumps(stats,indent=1));print('Verified:',len(validated),'artifacts,',len(coverage),'console matches,',len(cited),'cited files')
