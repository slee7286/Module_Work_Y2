from pathlib import Path
from hashlib import sha256
import json, subprocess, os
from pptx import Presentation
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
inputs={'main':ROOT/'Group Work/A6 Comprehensive Development Deck - Main.pptx','reconciled_v6':ROOT/'Group Work/A6-talk-v6-reconciled-2026-11-16.pptx','draft5':ROOT/'A6-Comprehensive-Development-Deck-Draft-5.pptx'}
records={}
for key,path in inputs.items():
    p=Presentation(path)
    rows=[]
    for i,s in enumerate(p.slides,1):
        rows.append({'number':i,'hidden':s._element.get('show')=='0','texts':[x.text for x in s.shapes if x.has_text_frame],'tables':[[[c.text for c in row.cells] for row in x.table.rows] for x in s.shapes if x.has_table],'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else '', 'shapes':len(s.shapes)})
    records[key]={'path':str(path),'sha256':sha256(path.read_bytes()).hexdigest(),'slide_count':len(rows),'slides':rows}
(HERE/'input-outlines.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
(HERE/'inputs.json').write_text(json.dumps({k:{a:b for a,b in v.items() if a!='slides'} for k,v in records.items()},indent=2))
out=HERE/'input-render';out.mkdir(exist_ok=True)
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-v',f'{ROOT}:/input:ro','-v',f'{out}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/input/Group Work/'+inputs['main'].name]
r=subprocess.run(cmd,text=True,capture_output=True,timeout=180);r.check_returncode()
(HERE/'input-render.log').write_text(r.stdout+'\n'+r.stderr)
subprocess.run(['pdftoppm','-scale-to','1200','-png',str(out/(inputs['main'].stem+'.pdf')),str(out/'slide')],check=True,timeout=120)
paths=sorted(out.glob('slide-*.png'))
for offset in range(0,len(paths),6):
    sheet=Image.new('RGB',(1920,1680),'#dfe3e3');d=ImageDraw.Draw(sheet)
    for j,path in enumerate(paths[offset:offset+6]):
        im=Image.open(path);im.thumbnail((940,525));x=j%2*960;y=j//2*560;sheet.paste(im,(x,y+28));d.text((x+10,y+5),f'Main input slide {offset+j+1}',fill='black')
    sheet.save(out/f'contact-{offset//6+1:02}.png')
print(json.dumps({'main_slides':len(records['main']['slides']),'rendered':len(paths),'snapshots_saved':True}))
