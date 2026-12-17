"""Read-only comparison and actual rendering of the two presentation inputs."""
from pathlib import Path
from hashlib import sha256
import json
import os
import subprocess
from pptx import Presentation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
INPUTS = {'draft5': ROOT/'A6-Comprehensive-Development-Deck-Draft-5.pptx',
          'reviewed': ROOT/'Group Work/A6-talk-v4-reviewed-2026-11-16.pptx'}

def leaves(shapes):
    for shape in shapes:
        if shape.shape_type == 6:
            yield from leaves(shape.shapes)
        else:
            yield shape

records = {}
for key, path in INPUTS.items():
    prs = Presentation(path)
    slides = []
    for i, slide in enumerate(prs.slides,1):
        shapes = list(leaves(slide.shapes))
        slides.append({'number':i, 'hidden':slide._element.get('show')=='0',
                       'texts':[s.text for s in shapes if s.has_text_frame and s.text.strip()],
                       'tables':[[[c.text for c in r.cells] for r in s.table.rows] for s in shapes if s.has_table],
                       'notes':slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else '',
                       'fonts':sorted({r.font.name for s in shapes if s.has_text_frame for p in s.text_frame.paragraphs for r in p.runs if r.font.name}),
                       'pictures':sum(s.shape_type==13 for s in shapes)})
    records[key] = {'path':str(path),'sha256':sha256(path.read_bytes()).hexdigest(),
                    'width':prs.slide_width,'height':prs.slide_height,'slides':slides}
    (HERE/f'{key}-outline.json').write_text(json.dumps(records[key],ensure_ascii=False,indent=2))
(HERE/'inputs.json').write_text(json.dumps({k:{a:b for a,b in v.items() if a!='slides'} for k,v in records.items()},indent=2))
# The uploaded deck has no hidden slides; this is the exact input, not a reconstruction.
out = HERE/'input-render';out.mkdir(exist_ok=True)
cmd = ['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}',
       '-e','HOME=/output','-v',f'{ROOT}:/input:ro','-v',f'{out}:/output','local/efds-slide-renderer:1',
       '-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf',
       '--outdir','/output','/input/'+INPUTS['draft5'].name]
r = subprocess.run(cmd,text=True,capture_output=True,timeout=180)
(HERE/'input-render.log').write_text(r.stdout+'\n'+r.stderr)
r.check_returncode()
pdf=out/(INPUTS['draft5'].stem+'.pdf')
subprocess.run(['pdftoppm','-scale-to','1300','-png',str(pdf),str(out/'slide')],check=True,timeout=120,stdout=subprocess.DEVNULL)
from PIL import Image,ImageDraw
paths=sorted(out.glob('slide-*.png'))
for offset in range(0,len(paths),6):
    sheet=Image.new('RGB',(1950,1170),'#e3e5e5');draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(paths[offset:offset+6]):
        im=Image.open(path);im.thumbnail((960,540));x=(j%2)*975;y=(j//2)*390
        im.thumbnail((960,350));sheet.paste(im,(x,y+25));draw.text((x+10,y+5),f'Draft 5 — slide {offset+j+1}',fill='black')
    sheet.save(out/f'contact-{offset//6+1:02}.png')
print(json.dumps({'input_counts':{k:len(v['slides']) for k,v in records.items()},
                  'draft5_fonts':sorted({f for s in records['draft5']['slides'] for f in s['fonts']}),
                  'rendered_slides':len(paths),'contacts':[str(p) for p in sorted(out.glob('contact-*.png'))]},indent=2))
