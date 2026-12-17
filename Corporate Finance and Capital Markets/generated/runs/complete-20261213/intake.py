from pathlib import Path as P
import os,json,shutil,hashlib,collections,pymupdf as f
from module_knowledge.sources import check_note_input
r=P('/home/siheon/projects/OneDrive/Corporate Finance and Capital Markets/generated/runs/complete-20261213');m=r.parents[2];files=[]
for folder,dirs,ff in os.walk(m,followlinks=False):
    dirs[:]=[d for d in dirs if d.casefold() not in {'project','projects','generated','notes','.git'}];files.extend(P(folder)/x for x in ff)
assert len(files)==108
prev=P(os.environ['TMPDIR'])/'cf-review/preview.json';assert P(json.loads(prev.read_text())['modules'][0]['output_root']).resolve()==r
r.mkdir(parents=True,exist_ok=False);shutil.copyfile(prev,r/'preview.json');shutil.copyfile(__file__,r/'intake.py')
ledger={};seen={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for i,p in enumerate(sorted(files),1):
    rel=p.relative_to(m);check_note_input(rel,m);assert not p.is_symlink();q=r/'snapshot'/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);h=sha(q);assert h==sha(p)
    k=f's{i:03}';item={'path':rel.as_posix(),'bytes':q.stat().st_size,'sha256':h}
    if q.suffix=='.pdf':
        d=f.open(q);item.update(pages=len(d),index=len(d.get_toc()),scant=[j+1 for j,x in enumerate(d) if len(x.get_text().strip())<16]);d.close()
    if q.suffix=='.txt':item['lines']=len(q.read_text().splitlines())
    if h in seen:item['identical_to']=seen[h];print('identical',k,seen[h])
    seen[h]=k;ledger[k]=item
(r/'sources.json').write_text(json.dumps(ledger,indent=2));print(len(ledger),len(seen),sum(q.get('pages',0) for q in ledger.values()),sum(q.get('lines',0) for q in ledger.values()))
