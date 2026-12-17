"""Render and verify replacement slides and the integrated talk."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import json,subprocess,os,re,zipfile
from pptx import Presentation
from PIL import Image,ImageDraw
from bs4 import BeautifulSoup
import markdown
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';OUT=HERE/'render';OUT.mkdir(exist_ok=True)
m=json.loads((SUP/'build-manifest.json').read_text());spec=json.loads((SUP/'slides.json').read_text());source=Path(m['output'])
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-v',f'{source.parent}:/input:ro','-v',f'{HERE}:/build:ro','-v',f'{OUT}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/input/'+source.name,'/build/New Siheon and Matteo Slides.pptx']
r=subprocess.run(cmd,capture_output=True,text=True,timeout=180);(SUP/'render.log').write_text(r.stdout+r.stderr);r.check_returncode()
new_pdf=OUT/'New Siheon and Matteo Slides.pdf';main_pdf=OUT/(source.stem+'.pdf')
subprocess.run(['pdftoppm','-scale-to','1500','-png',str(new_pdf),str(OUT/'slide')],check=True,timeout=120)
imgs=sorted(OUT.glob('slide-*.png'))
for off in range(0,len(imgs),4):
    sheet=Image.new('RGB',(1920,1160),'#dce1e1');draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(imgs[off:off+4]):
        im=Image.open(path);im.thumbnail((945,535));x=(j%2)*960;y=(j//2)*580;sheet.paste(im,(x,y+30));draw.text((x+12,y+8),spec['slides'][off+j]['id'],fill='black')
    sheet.save(OUT/f'contact-{off//4+1:02}.png')
checks=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
p=Presentation(source);b=Presentation(m['base'])
ck('66 slides, 20 visible and46 hidden',len(p.slides)==66 and [s._element.get('show')=='0' for s in p.slides]==[False]*20+[True]*46)
ck('Base file unchanged',sha256(Path(m['base']).read_bytes()).hexdigest()==json.loads((SUP/'input-snapshot.json').read_text())['sha256'])
ck('All59 original slides retained exactly once',all(sum(s.slide_id==old.slide_id for s in p.slides)==1 for old in b.slides))
def xml_no_show(s):
    el=deepcopy(s._element);el.attrib.pop('show',None);return str(el.xml)
ck('Every original slide body preserved except visibility',all(xml_no_show(old)==xml_no_show(next(s for s in p.slides if s.slide_id==old.slide_id)) for old in b.slides))
ck('First13 slides and notes unchanged',all(str(p.slides[i]._element.xml)==str(b.slides[i]._element.xml) and p.slides[i].notes_slide.notes_text_frame.text==b.slides[i].notes_slide.notes_text_frame.text for i in range(13)))
ck('Seven new scripts and titles read back exactly',all(d['script'] in p.slides[i+13].notes_slide.notes_text_frame.text and d['title'] in '\n'.join(sh.text for sh in p.slides[i+13].shapes if sh.has_text_frame) for i,d in enumerate(spec['slides'])))
ck('New blocks165 seconds each',all(sum(d['seconds'] for d in spec['slides'] if d['speaker']==name)==165 for name in ['Siheon','Matteo']))
ck('835speech+20handover remains855s',sum(d['seconds'] for d in spec['slides'])+sum(d['seconds'] for d in json.loads((HERE.parent/'reconciliation-main/main-blueprint.json').read_text())['main'][:13])+20==855)
for path,n in [(new_pdf,7),(main_pdf,20)]:
    info=subprocess.check_output(['pdfinfo',str(path)],text=True);ck(path.name+' page population',int(re.search(r'Pages:\s+(\d+)',info).group(1))==n)
ck('PPTX ZIP integrity',zipfile.ZipFile(source).testzip() is None)
collisions=[];bounds=[]
for no in range(13,20):
    shapes=[sh for sh in p.slides[no].shapes if sh.has_text_frame and sh.text.strip() or sh.shape_type==13]
    for sh in shapes:
        if sh.left<0 or sh.top<0 or sh.left+sh.width>p.slide_width or sh.top+sh.height>p.slide_height:bounds.append((no+1,sh.name))
    from itertools import combinations
    for a,bsh in combinations(shapes,2):
        dx=min(a.left+a.width,bsh.left+bsh.width)-max(a.left,bsh.left);dy=min(a.top+a.height,bsh.top+bsh.height)-max(a.top,bsh.top)
        if dx>9144 and dy>9144:collisions.append((no+1,a.name,bsh.name))
ck('New visible text and image bounds valid',not bounds,bounds);ck('No intersecting new text/image rectangles',not collisions,collisions)
# Keep each source-backed statement in the explanation; report mechanical citation scope separately.
r=subprocess.run(['python3','/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py','--ledger',str(SUP/'sources-ledger.json'),'verify',str(HERE/'NEW-SLIDES.md'),'--evidence'],capture_output=True,text=True)
(SUP/'citation-verification.txt').write_text(r.stdout+r.stderr);ck('Citations registered and evidence attached',r.returncode==0,r.stdout+r.stderr)
# Integrate visual previews into a compact companion page.
text=(HERE/'NEW-SLIDES.md').read_text()
for i,d in enumerate(spec['slides'],1):text=text.replace('## '+d['id']+' —',f'![{d["id"]} actual rendered slide](render/{imgs[i-1].name})\n\n## '+d['id']+' —')
html=markdown.markdown(text,extensions=['tables','toc','fenced_code'])
css=(HERE.parent/'main-handoff/assets/reader.css').read_text()
page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>New Siheon and Matteo outcome slides</title><style>'+css+'main{margin-left:0;margin:auto;max-width:1100px}img{max-width:100%}</style></head><body><main><p><a href="../../Group%20Work/'+source.name.replace(' ','%20')+'">Integrated PowerPoint</a> · <a href="New%20Siheon%20and%20Matteo%20Slides.pptx">New slides only</a> · <a href="render/New%20Siheon%20and%20Matteo%20Slides.pdf">New-slide PDF</a> · <a href="NEW-SLIDES.md">Markdown</a></p>'+html+'</main></body></html>'
(HERE/'index.html').write_text(page)
import sys
sys.path.insert(0,str(HERE.parent/'latex-rendering/support'))
from latex_math import render_folder as render_latex_math
render_latex_math(HERE)
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'failed':[c for c in checks if not c['pass']],'new_slides':7,'new_pdf':str(new_pdf),'main_pdf':str(main_pdf),'details':checks}
(SUP/'verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2))
if result['failed']:raise SystemExit(1)
