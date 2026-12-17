"""Compile local wrappers without writing outside tutorial/."""
from pathlib import Path
import subprocess,json
T=Path(__file__).resolve().parent;R=T.parent
exe='/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic'
results=[]
for edition in ['full','clean']:
    wrapper=T/f'validation-{edition}.tex'
    proc=subprocess.run([exe,'--keep-logs','--outdir',str(T),'-'],cwd=R,input=wrapper.read_text(),capture_output=True,text=True)
    (T/f'compile-{edition}.txt').write_text(proc.stdout+proc.stderr)
    for ext in ['pdf','log']:
        p=T/f'texput.{ext}'
        if p.exists():p.replace(T/f'validation-{edition}.{ext}')
    results.append({'edition':edition,'exit_code':proc.returncode,'warnings':[x for x in proc.stderr.splitlines() if 'Overfull' in x or 'Missing character' in x or x.startswith('error:')]})
    print(results[-1])
    if proc.returncode:print(proc.stderr[-3000:]);raise SystemExit(proc.returncode)
(T/'compile-status.json').write_text(json.dumps(results,indent=2))
