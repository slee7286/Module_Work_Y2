"""Snapshot separately authorised Mock 2; preserve the active Week 5 campaign."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
import pymupdf
from module_knowledge.preferences import preference_context
M=Path('/home/siheon/projects/OneDrive/Machine Learning')
P=Path('/home/siheon/projects/module-knowledge')
R=M/'generated/runs'/('mock-2-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
R.mkdir(parents=True,exist_ok=False)
for name in ['snapshot','extracted','source-renders','authoring','pdf-review','authoring-contract']:(R/name).mkdir()
records=[]
for name,role in [('mock2.pdf','mock_exam'),('mock2_solution.pdf','mock_exam_solutions')]:
    source=M/'source/exams'/name;target=R/'snapshot/source/exams'/name
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    with pymupdf.open(target) as doc:
        pages=[];out=R/'source-renders'/source.stem;out.mkdir()
        for i,page in enumerate(doc):
            pages.append({'page':i+1,'text':page.get_text()})
            page.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4),alpha=False).save(out/f'p{i+1:03}.png')
        records.append({'path':source.relative_to(M).as_posix(),'role':role,'pages':len(doc),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    (R/'extracted'/(name+'.json')).write_text(json.dumps(pages,ensure_ascii=False,indent=2)+'\n')
    (R/'extracted'/(name+'.txt')).write_text('\n\n'.join('=== PHYSICAL PAGE '+str(x['page'])+' ===\n'+x['text'] for x in pages))
for name in ['AGENTS.md','docs/agent-note-authoring.md','docs/feedback-learning.md','config/note-preferences.json']:
    shutil.copy2(P/name,R/'authoring-contract'/Path(name).name)
(R/'preferences-snapshot.json').write_text(json.dumps({s:preference_context(s,module='Machine Learning') for s in ['draft','outline','review']},ensure_ascii=False,indent=2)+'\n')
history=json.loads(Path('/home/siheon/projects/OneDrive/note-feedback/edits.json').read_text())
(R/'authoring-contract/relevant-feedback.json').write_text(json.dumps([x for x in history['entries'] if x.get('status')=='applied' and (x.get('preference_ids') or x['id'].startswith(('week-1-human','week-2-human')))],ensure_ascii=False,indent=2)+'\n')
(R/'source-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
(R/'run-status.json').write_text(json.dumps({'status':'authoring','authorisation':'Generate mock 2 notes simultaneously','scope':'Mock 2 question paper and matching supplied solution only','week5_campaign_unchanged':True},indent=2)+'\n')
(M/'generated/active-mock2-run.json').write_text(json.dumps({'run':str(R)},indent=2)+'\n')
print(json.dumps({'run':str(R),'sources':records},indent=2))
