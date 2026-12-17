"""Read back the real deck and PDFs; record content and preservation checks."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from urllib.parse import unquote
import json
import re
import shutil
import subprocess
import zipfile
import xml.etree.ElementTree as ET

from pptx import Presentation
import pymupdf
from PIL import Image, ImageOps, ImageDraw
from reportlab.pdfbase.ttfonts import TTFont

BUILD=Path(__file__).resolve().parent
PACK=BUILD.parent
REVIEW=PACK.parent
ROOT=REVIEW.parent
manifest=json.loads((BUILD/'build-manifest.json').read_text())
blueprint=json.loads((PACK/'support/deck-blueprint.json').read_text())
models=json.loads((REVIEW/'support/model-checks.json').read_text())
source=Path(manifest['output'])
prs=Presentation(source)
mainpdf=BUILD/'render'/(source.stem+'.pdf')
fullpdf=BUILD/'render/all-slides.pdf'
main=pymupdf.open(mainpdf);full=pymupdf.open(fullpdf)
checks=[]
def check(name,ok,detail=None): checks.append({'name':name,'passed':bool(ok),'detail':detail})
def norm(s): return ''.join(c.casefold() for c in s if c.isalnum())
def digest(p):return sha256(p.read_bytes()).hexdigest()

check('Actual deck reopens',len(prs.slides)==len(manifest['slides']))
visible=[i+1 for i,s in enumerate(prs.slides) if s._element.get('show','1')!='0']
check('Exactly main slides visible; backups actually hidden',visible==list(range(1,16)),visible)
check('Actual main PDF has 15 pages, no backup leakage',len(main)==15,len(main))
check('Inspection PDF contains every physical slide',len(full)==len(prs.slides),len(full))
check('All main scripts read back exactly',all(d['script'] in prs.slides[i].notes_slide.notes_text_frame.text for i,d in enumerate(blueprint['slides'])))
check('Every backup has substantive explanatory notes',all(len(s.notes_slide.notes_text_frame.text)>150 for s in list(prs.slides)[15:]))

outofbounds=[]; missing=[];text_overlaps=[]
for i,s in enumerate(prs.slides):
    pdftext=norm(full[i].get_text())
    text_boxes=[]
    for shape in s.shapes:
        if shape.left<0 or shape.top<0 or shape.left+shape.width>prs.slide_width+100 or shape.top+shape.height>prs.slide_height+100:
            outofbounds.append({'slide':i+1,'shape':shape.name})
        if shape.has_text_frame and shape.text.strip():
            text=shape.text
            if norm(text) not in pdftext:
                # Text extraction can place runs/spans in separate order; check every line separately.
                if not all(norm(line) in pdftext for line in text.splitlines() if norm(line)):
                    missing.append({'slide':i+1,'text':text})
            text_boxes.append(shape)
    for a_index,a in enumerate(text_boxes):
        for b in text_boxes[a_index+1:]:
            iw=min(a.left+a.width,b.left+b.width)-max(a.left,b.left)
            ih=min(a.top+a.height,b.top+b.height)-max(a.top,b.top)
            if iw>5000 and ih>5000:
                text_overlaps.append({'slide':i+1,'a':a.text,'b':b.text,'intersection_emu':[iw,ih]})
check('All objects stay on slide',not outofbounds,outofbounds)
check('All native visible text survives PDF rendering',not missing,missing)
check('No intersecting text boxes',not text_overlaps,text_overlaps)
font_file=subprocess.check_output(['fc-match','-f','%{file}','Liberation Sans'],text=True).strip()
font=TTFont('visible-glyph-check',font_file)
unsupported=sorted({char for s in prs.slides for shape in s.shapes if shape.has_text_frame
                    for char in shape.text if not char.isspace() and ord(char) not in font.face.charToGlyph})
check('Every native visible character exists in the chosen font',not unsupported,unsupported)

# The precise model leaves and tables survive into actual editable shapes.
for ident,key in [('R02','pre_merger'),('R03','post_merger'),('R07','arbitration')]:
    idx=next(i for i,d in enumerate(manifest['slides']) if d['id']==ident)
    texts=[s.text.strip() for s in prs.slides[idx].shapes if s.has_text_frame]
    a,b=models['offer_games'][key]['fallback']
    check(ident+' exact accepted/rejected leaves',texts.count(f'({a}, {b})')==2 and texts.count('(50, 50)')==1 and texts.count('(60, 40)')==1)
for ident,key in [('B01a','pre_merger'),('B01b','post_merger'),('B01c','arbitration'),('B01d','lower_recapture')]:
    idx=next(i for i,d in enumerate(manifest['slides']) if d['id']==ident)
    texts=Counter(s.text.strip() for s in prs.slides[idx].shapes if s.has_text_frame)
    cells=Counter(str(tuple(cell)) for row in models['offer_games'][key]['complete_matrix'] for cell in row)
    check(ident+' exact full contingent-strategy matrix',all(texts[k]>=v for k,v in cells.items()))
idx=next(i for i,d in enumerate(manifest['slides']) if d['id']=='R04')
retail_text=Counter(s.text.strip().replace(' ','') for s in prs.slides[idx].shapes if s.has_text_frame)
expected=Counter(str(tuple(cell)).replace(' ','') for model in ['retail_baseline','retail_higher_rival_cost'] for row in models[model]['matrix'] for cell in row)
check('Both exact retail matrices retained',all(retail_text[k]>=v for k,v in expected.items()))
with zipfile.ZipFile(source) as z:
    check('PPTX ZIP integrity',z.testzip() is None)
    # Embedded source chart must be the real image bytes, not guessed chart points.
    figure_digest=digest(ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png')
    matches=[n for n in z.namelist() if n.startswith('ppt/media/') and sha256(z.read(n)).hexdigest()==figure_digest]
    check('Original source chart embedded unchanged',bool(matches),matches)
    badxml=[]
    for n in z.namelist():
        if n.endswith('.xml'):
            try:ET.fromstring(z.read(n))
            except ET.ParseError:badxml.append(n)
    check('All OOXML parses',not badxml,badxml)

snapshot=json.loads((REVIEW/'support/source-snapshot.json').read_text())
changed=[r['path'] for r in snapshot if not Path(r['path']).exists() or digest(Path(r['path']))!=r['sha256']]
check('All original source files preserved',not changed,{'count':len(snapshot),'changed':changed})
check('Original v3 unchanged since build',digest(ROOT/'Group Work/A6-talk-v3-2026-11-16.pptx')==manifest['original_sha256'])
git=subprocess.check_output(['git','-C','/home/siheon/projects/a6-autumn-projects','status','--porcelain'],text=True)
check('Reference repo unchanged',git=='',git)
check('Planning time remains 14:25 with handovers',manifest['time_budget_seconds']==865)

# Render every real page to PNG and generate numbered review contact sheets.
image_dir=BUILD/'render/pages';image_dir.mkdir(exist_ok=True)
for i,page in enumerate(full):
    pix=page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False)
    pix.save(image_dir/f'slide-{i+1:02}.png')
contact_paths=[]
for start in range(0,len(full),4):
    sheet=Image.new('RGB',(1920,1160),'#d5d7d3')
    draw=ImageDraw.Draw(sheet)
    for n in range(start,min(start+4,len(full))):
        image=Image.open(image_dir/f'slide-{n+1:02}.png').convert('RGB')
        image=ImageOps.contain(image,(940,530))
        col=(n-start)%2;row=(n-start)//2
        x=10+col*960;y=35+row*580
        sheet.paste(image,(x,y))
        draw.text((x,y-25),f"{n+1:02}  {manifest['slides'][n]['id']}",fill='black')
    path=BUILD/'render'/f'contact-{start//4+1:02}.png';sheet.save(path);contact_paths.append(str(path))

receipt={'status':'PASS' if all(c['passed'] for c in checks) else 'FAIL','checks':checks,
         'pptx':str(source),'main_pdf':str(mainpdf),'all_slide_pdf':str(fullpdf),
         'visible_slides':len(visible),'hidden_backup_slides':len(prs.slides)-len(visible),
         'rendered_pages':len(full),'contact_sheets':contact_paths,'visual_review_completed':False,
         'scope':'Actual OOXML read-back, exact models/scripts, image identity, real LibreOffice PDF output, text/geometry and original input preservation. Visual review is separate; planned timing is not rehearsal.'}
(BUILD/'verification.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps({'status':receipt['status'],'checks':len(checks),'failed':[c for c in checks if not c['passed']],
                  'visible':len(visible),'hidden':len(prs.slides)-len(visible),'contacts':contact_paths},indent=2))
if receipt['status']=='PASS':
    shutil.copyfile(mainpdf,source.with_suffix('.pdf'))
else:
    raise SystemExit(1)
