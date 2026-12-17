from pathlib import Path
import json,hashlib,re
from datetime import datetime,timezone
import pymupdf
R=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
save=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
g=json.loads((R/'generation-report.json').read_text())
v=json.loads((R/'final-verification.json').read_text());assert v['status']=='passed'
assert len(g['compiled'])==6
locations=[]
for a in g['compiled']:
 p=Path(a['pdf']);assert sha(p)==a['sha256']
 with pymupdf.open(p) as doc:
  for i,page in enumerate(doc):
   text=page.get_text()
   headings=[line.strip() for line in text.splitlines() if re.search(r'PS[23].*Q[1-4]|Cournot|Bertrand|reputation|Reputation|non-assessed|nonofficial',line)]
   if headings:locations.append({'pdf':str(p),'physical_page':i+1,'headings_or_review_terms':headings,'pdf_sha256':a['sha256']})
visual={'status':'passed','scope':'Representative final contact-sheet samples from all six editions; layout, citations, equations, tables, diagrams and question-answer boundaries checked. Not exhaustive glyph-by-glyph or independent semantic certification.','pdf_hashes':{a['pdf']:a['sha256'] for a in g['compiled']}}
save(R/'pdf-review/visual-review.json',visual);save(R/'final-page-map.json',locations)
g.update(status='completed',completed_at=datetime.now(timezone.utc).isoformat(),final_verification=str(R/'final-verification.json'),visual_review=visual,final_page_map=str(R/'final-page-map.json'))
save(R/'generation-report.json',g)
p=R.parents[2]/'generated/week-1-to-5-campaign.json';c=json.loads(p.read_text());assert not c['weeks']['5']['generation_started']
c['weeks']['4'].update(status='completed',artifacts=g['compiled']);c['next_permission_question']='May I generate Week 5 now?'
c['final_assembly']['week4_lecture_ledger']=str(R/'lecture/cross-week-ledger.json')
c['final_assembly']['week4_tutorial_ledger']=str(R/'tutorial/assembly-ledger.json')
c['final_assembly']['week4_merge_rule']='Retain PS2 original questions once; keep Week3 independent and Week4 supplied tutorial-written answers as distinct adjacent authorities. PS3 independent answers remain nonofficial and match future answers by stable IDs.'
save(p,c);assert json.loads(p.read_text())['weeks']['4']['status']=='completed'
print(json.dumps({'status':'completed','final_checks':v['check_count'],'combined':[(Path(a['pdf']).name,a['pages']) for a in g['compiled'] if Path(a['pdf']).parent==R]}))
