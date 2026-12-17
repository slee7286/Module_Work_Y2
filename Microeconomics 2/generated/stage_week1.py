"""Freeze authorised Microeconomics 2 Week 1 and record cross-week assembly policy."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
import pymupdf
from module_knowledge.preferences import preference_context
M=Path('/home/siheon/projects/OneDrive/Microeconomics 2');P=Path('/home/siheon/projects/module-knowledge')
R=M/'generated/runs'/('week-1-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
R.mkdir(parents=True,exist_ok=False)
for n in ['snapshot','extracted','source-renders','lecture','tutorial','authoring-contract','pdf-review']:(R/n).mkdir()
records=[]
for kind,folder in [('lectures','2026-10-05_01'),('tutorials','2026-10-08_01')]:
 for f in sorted((M/'source'/kind/folder).iterdir()):
  if not f.is_file():continue
  dest=R/'snapshot'/f.relative_to(M);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
  item={'path':f.relative_to(M).as_posix(),'component':'lecture' if kind=='lectures' else 'tutorial','sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
  if f.suffix=='.pdf':
   doc=pymupdf.open(dest);item['pages']=len(doc);pages=[];out=R/'source-renders'/f.stem;out.mkdir()
   for i,page in enumerate(doc):
    pages.append({'page':i+1,'text':page.get_text()});page.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False).save(out/f'p{i+1:03}.png')
   (R/'extracted'/(f.name+'.json')).write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n');(R/'extracted'/(f.name+'.txt')).write_text('\n\n'.join('=== PHYSICAL PAGE '+str(x['page'])+' ===\n'+x['text'] for x in pages))
  else:
   lines=dest.read_text().splitlines();item['lines']=len(lines);(R/'extracted'/f.name).write_text('\n'.join(f'{i}: {s}' for i,s in enumerate(lines,1)))
  records.append(item)
(R/'source-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
for n in ['AGENTS.md','docs/agent-note-authoring.md','docs/feedback-learning.md','config/note-preferences.json']:shutil.copy2(P/n,R/'authoring-contract'/Path(n).name)
(R/'preferences-snapshot.json').write_text(json.dumps({s:preference_context(s,module='Microeconomics 2') for s in ['draft','outline','review']},ensure_ascii=False,indent=2)+'\n')
h=json.loads(Path('/home/siheon/projects/OneDrive/note-feedback/edits.json').read_text());(R/'authoring-contract/relevant-feedback.json').write_text(json.dumps([x for x in h['entries'] if x.get('status')=='applied'],ensure_ascii=False,indent=2)+'\n')
c={'module':'Microeconomics 2','current_authorised_week':1,'current_run':str(R),'weeks':{str(w):{'status':'authoring' if w==1 else 'awaiting_permission','generation_started':w==1} for w in range(1,6)},'permission_policy':'Finish and verify one week, then ask permission for the next.','final_assembly':{'status':'pending_week_1_to_5_completion','policy':'Merge into one ordered mega document after all authorised weeks are complete. Group each entire problem set with its matching solutions, even when supplied in different weeks. Preserve source teaching-week metadata and stable problem/subpart IDs; deduplicate repeated questions and link all solution authorities.','cross_week_links':[{'id':'PS1','question_source':'source/tutorials/2026-10-08_01/PS 1.pdf','question_week':1,'solution_source':'source/tutorials/2026-10-22_03/PS1 solutions.pdf','solution_week':3,'solution_status':'deferred_until_week_3_authorised'}]},'scope_decisions':['Note 1.pdf is stored in Week1 but explicitly supplements Lecture2; inspect for Week1 consumer/producer-surplus sections and defer later monopoly/pricing sections with exact page/section accounting. Do not silently omit or assign whole note by filename.']}
(M/'generated/week-1-to-5-campaign.json').write_text(json.dumps(c,indent=2)+'\n');print(json.dumps({'run':str(R),'sources':records},indent=2))
