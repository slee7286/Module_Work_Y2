"""Render the real reconciled deck and an inspection copy with all backups visible."""
from pathlib import Path
import json
import os
import subprocess
from pptx import Presentation
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
manifest=json.loads((HERE/'build-manifest.json').read_text())
source=Path(manifest['output']);out=HERE/'render';out.mkdir(exist_ok=True)
all_path=HERE/'all-slides.pptx'
prs=Presentation(source)
for s in prs.slides:s._element.attrib.pop('show',None)
prs.save(all_path)
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}',
     '-e','HOME=/output','-v',f'{source.parent}:/input:ro','-v',f'{HERE}:/build:ro',
     '-v',f'{out}:/output','local/efds-slide-renderer:1',
     '-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output',
     '/input/'+source.name,'/build/all-slides.pptx']
r=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
(HERE/'render.log').write_text(r.stdout+'\n'+r.stderr);r.check_returncode()
for p in [out/(source.stem+'.pdf'),out/'all-slides.pdf']:
    if not p.is_file():raise RuntimeError('Missing actual PDF '+str(p))
pages=out/'pages';pages.mkdir(exist_ok=True)
subprocess.run(['pdftoppm','-scale-to','1500','-png',str(out/'all-slides.pdf'),str(pages/'slide')],check=True,timeout=120,stdout=subprocess.DEVNULL)
paths=sorted(pages.glob('slide-*.png'))
for offset in range(0,len(paths),4):
    sheet=Image.new('RGB',(1920,1160),'#e1e4e4');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(paths[offset:offset+4]):
        im=Image.open(p);im.thumbnail((945,535));x=(j%2)*960;y=(j//2)*580
        sheet.paste(im,(x,y+30));row=manifest['manifest'][offset+j]
        draw.text((x+12,y+8),f"{offset+j+1}: {row['id']} "+('HIDDEN BACKUP' if row['hidden'] else 'MAIN SHOW'),fill='black')
    sheet.save(out/f'contact-{offset//4+1:02}.png')
print(json.dumps({'main_pdf':str(out/(source.stem+'.pdf')),'slides_rendered':len(paths),'contact_sheets':len(list(out.glob('contact-*.png')))},indent=2))
