"""Freeze authorised Microeconomics 2 Week 2 and record cross-week assembly policy."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
import pymupdf
from module_knowledge.preferences import preference_context
M=Path('/home/siheon/projects/OneDrive/Microeconomics 2');P=Path('/home/siheon/projects/module-knowledge')
R=M/'generated/runs'/('week-2-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
R.mkdir(parents=True,exist_ok=False)
for n in ['snapshot','extracted','source-renders','lecture','tutorial','authoring-contract','pdf-review']:(R/n).mkdir()
records=[]
for kind,folder in [('lectures','2026-10-12_02'),('tutorials','2026-10-15_02')]:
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
note=M/'source/lectures/2026-10-05_01/Note 1.pdf'
dest=R/'snapshot'/note.relative_to(M);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(note,dest)
doc=pymupdf.open(dest);pages=[];out=R/'source-renders'/note.stem;out.mkdir()
for i,page in enumerate(doc):
 pages.append({'page':i+1,'text':page.get_text()});page.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False).save(out/f'p{i+1:03}.png')
(R/'extracted'/(note.name+'.json')).write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n');(R/'extracted'/(note.name+'.txt')).write_text('\n\n'.join('=== PHYSICAL PAGE '+str(x['page'])+' ===\n'+x['text'] for x in pages))
records.append({'path':note.relative_to(M).as_posix(),'component':'lecture','pages':len(doc),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'scope':'Sections 3–5 deferred from Week1; section2 already covered, reuse/cross-reference only'})
(R/'source-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
for n in ['AGENTS.md','docs/agent-note-authoring.md','docs/feedback-learning.md','config/note-preferences.json']:shutil.copy2(P/n,R/'authoring-contract'/Path(n).name)
(R/'preferences-snapshot.json').write_text(json.dumps({s:preference_context(s,module='Microeconomics 2') for s in ['draft','outline','review']},ensure_ascii=False,indent=2)+'\n')
h=json.loads(Path('/home/siheon/projects/OneDrive/note-feedback/edits.json').read_text());(R/'authoring-contract/relevant-feedback.json').write_text(json.dumps([x for x in h['entries'] if x.get('status')=='applied'],ensure_ascii=False,indent=2)+'\n')
campaign_path=M/'generated/week-1-to-5-campaign.json'
c=json.loads(campaign_path.read_text());assert c['weeks']['1']['status']=='completed' and not c['weeks']['2']['generation_started']
c['current_authorised_week']=2;c['current_run']=str(R);c['weeks']['2'].update({'status':'authoring','generation_started':True,'authorisation':'Yes, in reply to Week 2 permission request','run':str(R)})
campaign_path.write_text(json.dumps(c,indent=2)+'\n');print(json.dumps({'run':str(R),'sources':records},indent=2))
