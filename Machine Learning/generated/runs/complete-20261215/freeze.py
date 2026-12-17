import hashlib,json,os,shutil,subprocess
from pathlib import Path
here=Path(__file__).parent; m=here.parents[2]; repo=m.parent.parent/'module-knowledge';snap=here/'snapshot';snap.mkdir(exist_ok=False)
cmd=[repo/'.venv/bin/module-knowledge','generate-y2','--year-root',m.parent,'--output-root',m.parent,'--in-module-generated','--academic-year','2026-27','--module',m.name,'--weeks','6-10','--run-name',here.name,'--dry-run']
(here/'preview.json').write_bytes(subprocess.check_output(cmd,cwd=repo))
ledger={}
for kind in ['lectures','tutorials','exams/finals']:
 for d,ds,files in os.walk(m/'source'/kind):
  ds[:]=[x for x in ds if x.lower() not in ('project','projects') and (not x.startswith('2026-') or int(x[-2:])>=6)]
  for n in sorted(files):
   f=Path(d)/n; r=f.relative_to(m/'source');t=snap/r;t.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,t);assert f.read_bytes()==t.read_bytes();ledger[str(r)]=hashlib.sha256(t.read_bytes()).hexdigest()
(here/'inventory.json').write_text(json.dumps(ledger,indent=2));print(m,len(ledger))
