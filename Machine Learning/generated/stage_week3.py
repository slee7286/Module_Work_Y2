"""Freeze the explicitly authorised week 3 corpus; originals remain read-only."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import pymupdf
from module_knowledge.preferences import preference_context

MODULE=Path('/home/siheon/projects/OneDrive/Machine Learning')
PROJECT=Path('/home/siheon/projects/module-knowledge')

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def main():
    now=datetime.now(timezone.utc)
    run=MODULE/'generated/runs'/('week-3-'+now.strftime('%Y%m%dT%H%M%SZ'))
    run.mkdir(parents=True,exist_ok=False)
    for folder in ('snapshot','extracted','source-renders','lecture','tutorial','pdf-review'):(run/folder).mkdir()
    records=[]
    for kind,folder in [('lectures','2026-10-19_03'),('tutorials','2026-10-22_03')]:
        for path in sorted((MODULE/'source'/kind/folder).iterdir()):
            if not path.is_file():continue
            relative=path.relative_to(MODULE);dest=run/'snapshot'/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
            role=('lecture_transcript' if path.suffix=='.txt' else 'lecture_solution_slides' if '_sol' in path.stem else 'lecture_slides') if kind=='lectures' else ('supplied_solution_code' if path.suffix=='.py' else 'problem_set_solutions' if '_sol' in path.stem else 'problem_set' if path.name=='PS2.pdf' else 'tutorial_polls')
            item={'path':relative.as_posix(),'role':role,'sha256':sha(dest),'bytes':dest.stat().st_size,'component':'lecture' if kind=='lectures' else 'tutorial'}
            if path.suffix=='.pdf':
                with pymupdf.open(dest) as doc:
                    item['pages']=len(doc);pages=[]
                    for i,page in enumerate(doc):
                        pages.append({'page':i+1,'text':page.get_text()})
                        folder=run/'source-renders'/path.stem;folder.mkdir(exist_ok=True)
                        page.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False).save(folder/f'p{i+1:03}.png')
                    save(run/'extracted'/(path.name+'.json'),pages)
                    (run/'extracted'/(path.name+'.txt')).write_text('\n\n'.join(f'=== PHYSICAL PDF PAGE {p["page"]} ===\n{p["text"]}' for p in pages))
            elif path.suffix in ('.txt','.py'):
                lines=dest.read_text().splitlines();item['lines']=len(lines)
                (run/'extracted'/(kind+'-'+path.name)).write_text('\n'.join(f'{i}: {line}' for i,line in enumerate(lines,1))+'\n')
            records.append(item)
    assert len(records)==8
    save(run/'source-manifest.json',records)
    save(run/'preferences-snapshot.json',{s:preference_context(s,module='Machine Learning') for s in ('draft','outline','review')})
    for source in ('AGENTS.md','docs/agent-note-authoring.md','docs/feedback-learning.md','config/note-preferences.json'):
        target=run/'authoring-contract'/Path(source).name;target.parent.mkdir(exist_ok=True);shutil.copy2(PROJECT/source,target)
    history=json.loads(Path('/home/siheon/projects/OneDrive/note-feedback/edits.json').read_text())
    save(run/'authoring-contract/relevant-feedback.json',[x for x in history['entries'] if x.get('status')=='applied' and (x.get('preference_ids') or x['id'].startswith(('week-1-human','week-2-human')))])
    campaign_path=MODULE/'generated/week-2-to-5-campaign-20261106.json';campaign=json.loads(campaign_path.read_text())
    assert campaign['weeks']['4']['generation_started'] is False and campaign['weeks']['5']['generation_started'] is False
    campaign['current_authorised_week']=3;campaign['current_run']=str(run);campaign['weeks']['3']={'status':'authoring','generation_started':True,'authorisation':'Make the week 3 notes','run':str(run),'authorised_at':now.isoformat()};campaign['next_permission_question']='May I generate week 4 now?';save(campaign_path,campaign)
    save(MODULE/'generated/active-week3-run.json',{'run':str(run)})
    print(json.dumps({'run':str(run),'sources':records},indent=2))

if __name__=='__main__':main()
