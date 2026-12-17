"""Render the actual PPTX, plus an inspection-only copy with backups visible."""
from pathlib import Path
import json
import os
import subprocess
from pptx import Presentation

BUILD=Path(__file__).resolve().parent
manifest=json.loads((BUILD/'build-manifest.json').read_text())
source=Path(manifest['output'])
render=BUILD/'render';render.mkdir(exist_ok=True)
all_path=BUILD/'all-slides.pptx'
prs=Presentation(source)
for s in prs.slides:
    if 'show' in s._element.attrib:
        del s._element.attrib['show']
prs.save(all_path)
command=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}',
         '-e','HOME=/output','-v',f'{source.parent}:/input:ro','-v',f'{BUILD}:/build:ro',
         '-v',f'{render}:/output','local/efds-slide-renderer:1',
         '-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output',
         '/input/'+source.name,'/build/all-slides.pptx']
result=subprocess.run(command,capture_output=True,text=True,timeout=180)
(BUILD/'render-command.log').write_text(result.stdout+'\n'+result.stderr)
print(result.stdout);print(result.stderr)
result.check_returncode()
for path in [render/(source.stem+'.pdf'),render/'all-slides.pdf']:
    if not path.is_file() or path.stat().st_size<1000:
        raise RuntimeError('Missing real render: '+str(path))
print(json.dumps({'main_pdf':str(render/(source.stem+'.pdf')),'inspection_pdf':str(render/'all-slides.pdf')},indent=2))
