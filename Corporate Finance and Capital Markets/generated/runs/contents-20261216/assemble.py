"""Prepare trusted components and compile with module_knowledge from the repository venv. No original is edited."""
from pathlib import Path as P
import os,json,sys,re,shutil,hashlib
from collections import defaultdict
from module_knowledge import latex
from module_knowledge.authoring import build_notes
from module_knowledge.build import compile_notes
from module_knowledge.sources import check_note_input
r=P(__file__).resolve().parent
m=r.parents[2]
prior=r.parent/'complete-20261213'
L=json.loads((prior/'sources.json').read_text())
name='Corporate_Finance_and_Capital_Markets_Complete'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
events=[]
def add(key,label,n,title,date,ids):
 events.append(dict(key=key,label=label,number=str(n),title=title,date=date,expected=[f's{i:03}' for i in ids]))
add('intro','Section',0,'Course map and prereading','Autumn 2026',[3,13,15,17,20,4,98,108])
titles=['The objective of the corporation','Present values and interest rates','Bonds and shares','Investment criteria','Practical capital budgeting','Portfolios and diversification','The capital asset pricing model','Market efficiency','Issuing securities','Payout policy','Capital structure','Investment and financing decisions','Valuing firms and DV Press','Risk management and derivative pricing']
dates=['6 October','13 October','15 October','20 and 22 October','22 October','27 October','29 October','3 November','5 November','10 November','17 and 24 November','1 December','1 December','8 December']
keys=[[16,18,19,21],range(22,26),range(26,30),range(30,38),range(34,38),range(38,42),range(42,46),range(46,50),range(50,54),range(54,58),range(58,66),range(66,70),[66,67,68,*range(70,75)],range(75,79)]
for i,(title,date,ids) in enumerate(zip(titles,dates,keys,strict=True),1):add(f'l{i:02}','Section',i,title,date+' 2026',ids)
for i,(title,date) in enumerate(zip(['Wealth and consumption','Discount factors and forward rates','Securities and project choice','Cash-flow analysis','Portfolios and the CAPM','Efficiency and rights issues','Payout and leverage','Debt, tax and distress','Financing and valuation'],['8–9 October','15–16 October','22–23 October','29–30 October','5–6 November','November','19–20 November','November','3–4 December'],strict=True),1):
 ids=range(83+3*(i-1),86+3*(i-1)) if i<8 else ([104,106,107] if i==8 else [105]);add(f't{i:02}','Tutorial',i,title+(f' and Problem Set {i}' if i<9 else ''),date+' 2026',ids)
add('ps09','Problem Set',9,'Valuation and options','December 2026',[108]);add('calc','Practical guide','A','Financial calculator','2026–27',[1,2]);add('guide','Revision guide','B','Exam structure and formula sheet','December 2026',[4,13,15,79,80]);
for j in range(1,5):add('ex'+str(j),'Example exam',j,'Questions and worked solutions','2026–27',[3+2*j,4+2*j])
add('review','Review paper','5','Final tutorial and worked solutions','10–11 December 2026',[13,14,79,80]);add('readA','Reading','I','Value, risk, funding and capital structure','BMAE 2025, Chapters 1–18',[81,82]);add('readB','Reading','II','Governance, options and financial policy','BMAE 2025, Chapters 19–34',[82])
assert set().union(*(set(e['expected']) for e in events))==set(L)
def prepare(out,selected):
 paths=[]; allkeys=set(); os.environ['NOTES_OFFLINE']='1'
 assert selected==events
 baseline=load(prior/'book01'/'map.json')
 for rec in L.values():
  rel=P(rec['path']); assert not rel.is_absolute() and all(p.lower() not in {'project','projects','..'} for p in rel.parts[:-1])
  frozen=prior/'snapshot'/rel
  assert frozen.resolve()==frozen and sha(frozen)==rec['sha256']
 save(out/'source-record.json',{'snapshot':str(prior/'snapshot'),'sources':L})
 for e in selected:
  k=e['key']; src=prior/k; stage=out/'components'/k;stage.mkdir(parents=True);text=(src/'body.tex').read_text(); used=defaultdict(list)
  def sub(c):
   ident,loc=c[1],c[2];rec=L[ident];used[ident].append(loc);return r'\sourcecite{'+rec['path']+'}{'+loc+'}'
  text=re.sub(r'\\sourcecite\{(s\d{3})\}\{([^{}]+)\}',sub,text)
  assert set(e['expected'])<=set(used),(k,'missing',set(e['expected'])-set(used));allkeys.update(used)
  assert not re.search(r'\\(?:input|include|write|openout|read|immediate|documentclass|usepackage)\b',text)
  assets=sorted(set(re.findall(r'\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}',text)))
  for asset in assets:
   assert P(asset).name==asset and (src/asset).resolve().is_relative_to(src) and not (src/asset).is_symlink();shutil.copyfile(src/asset,stage/asset)
  groups={'l07':'Theory and applications (continued)','t01':'Tutorials and problem sets','calc':'Calculation and examination guides','ex1':'Practice papers','readA':'Textbook reading notes'}
  nxt=selected[selected.index(e)+1] if selected.index(e)+1<len(selected) else None
  if nxt and nxt['key'] in groups:
   jump=r'\protect\clearpage ' if nxt['key']!='ex1' else ''
   text+='\n'+r'\addtocontents{toc}{'+jump+r'\protect\studygroup{'+groups[nxt['key']]+'}}'
  (stage/'chapter.tex').write_text(text.strip()+'\n')
  anchors=[]
  for title in re.findall(r'\\subsection\{([^{}]+)\}',text):
   if re.match(r'Question \d',title):anchors.append(re.match('Question [0-9]+',title)[0]);continue
   head=re.match(r"[A-Za-z0-9 ,:]+",title);a=head[0].strip() if head else ''
   if len(a)>7 and len(a)<90:anchors.append(a)
  sources=[dict(path=L[i]['path'],id=i,locator='; '.join(dict.fromkeys(loc))) for i,loc in used.items()]
  # Keep the actual taught section numbers; e.g. one lecture spans S12 and S13.
  kind='tutorials' if k.startswith('t') else 'resources'
  chapter={a:e[a] for a in ('number','label','date','title')}
  if k=='ps09':chapter.update(number='09',label='Problem Set')
  if k.startswith('ex'): chapter['number']='E'+e['number']; chapter['label']='Paper'; chapter['title']='Example exam '+e['number']+' with worked solutions'
  if k=='review': chapter['number']='R';chapter['label']='Paper';chapter['title']='Review session exam with worked solutions'
  chapter.update(body_file='chapter.tex',sources=sources,reading_checks=anchors)
  doc={'module':m.name,'academic_year':'2026–27','title':e['title'],'source_files':[dict(id=i,path=L[i]['path'],sha256=L[i]['sha256']) for i in used],kind:[chapter],'assets':assets}
  save(stage/'manifest.json',doc); paths.append(stage/'manifest.json'); e['used']=list(used);e['anchors']=anchors;e['body_sha256']=sha(src/'body.tex');e['assets']=assets
 assert baseline==selected, 'Content or evidence differs from reviewed chapters'
 save(out/'map.json',selected);print(out.name,len(paths),'components',len(allkeys),'source paths',flush=True)
 if len(selected)==len(events):assert allkeys==set(L)
 return paths

def main():
 out=r/sys.argv[1];assert out.parent==r;out.mkdir(exist_ok=False);options=sys.argv[2:];filterkeys=[q for q in options if not q.startswith('--')];selected=[e for e in events if not filterkeys or e['key'] in filterkeys];assert selected
 paths=prepare(out,selected); latex._TEMPLATE=r/'template.tex';dest=out/'publication'
 shutil.copyfile(r/'template.tex',out/'template.tex')
 report=build_notes(paths,prior/'snapshot',dest,name,pdf='--standalone' in options);data=load(P(report['report']))
 if '--standalone' not in options:
  data['artifacts']=data['artifacts'][-2:]; compile_notes(data)
 save(out/'checks.json',data)
 for x in data['artifacts']:
  if x['issues'] or len(data['artifacts'])==2:print(P(x['tex']).name,x['status'],x.get('pages'),len(x['issues']),x['issues'][:5],x.get('log','')[-600:] if x['status']!='ok' else '')
 print(data['status']);assert data['status']=='checks-passed'
if __name__=='__main__':main()