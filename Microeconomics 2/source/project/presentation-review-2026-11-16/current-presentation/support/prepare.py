"""Snapshot and faithfully render the exact latest supplied group deck."""
from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageDraw
from pptx import Presentation
import json,subprocess,os,re,shutil
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ROOT=HERE.parent;PROJECT=ROOT.parent
SOURCE=PROJECT/'A6_Microeconomics2_ATT-TimeWarner_Slides_NoNotes.pptx';RENDER=HERE/'render';RENDER.mkdir(exist_ok=True)
INDEX=ROOT/'index.html'
if not (SUP/'previous-index.html').exists():shutil.copy2(INDEX,SUP/'previous-index.html')
original=SOURCE.read_bytes();digest=sha256(original).hexdigest();p=Presentation(SOURCE)
def shapes(items):
    for sh in items:
        yield sh
        if sh.shape_type==6:yield from shapes(sh.shapes)
def strings(s):
    out=[]
    for sh in shapes(s.shapes):
        if sh.has_text_frame and sh.text.strip():out.append(sh.text)
        if sh.has_table:out.extend(' | '.join(c.text for c in row.cells) for row in sh.table.rows)
    return out
rows=[];show=0
for i,s in enumerate(p.slides,1):
    visible=s._element.get('show')!='0'
    if visible:show+=1
    ts=strings(s);title=ts[0] if ts else 'Slide '+str(i)
    label=next((x for x in reversed(ts) if re.fullmatch(r'\d+ / 42',x.strip())),None)
    equations=[sh._pic.nvPicPr.cNvPr.get('descr','').removeprefix('LaTeX equation: ') for sh in shapes(s.shapes) if sh.shape_type==13 and sh._pic.nvPicPr.cNvPr.get('descr','').startswith('LaTeX equation: ')]
    rows.append({'physical':i,'slide_id':s.slide_id,'visible':visible,'show_position':show if visible else None,'title':title,'printed_label':label,'text':ts,'equations':equations,'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''})
assert len(rows)==43 and show==37 and sum(not r['visible'] for r in rows)==6
assert all(not r['notes'].strip() for r in rows)
# Preview-only fallback: this renderer otherwise substitutes the subscript j
# with a membership glyph. Preserve every source character and the source file.
for sh in shapes(p.slides[10].shapes):
    if sh.has_text_frame:
        for paragraph in sh.text_frame.paragraphs:
            for run in paragraph.runs:
                if '\u2c7c' in run.text:run.font.name='DejaVu Sans'
p.save(SUP/'native-show.pptx')
for s in p.slides:s._element.attrib.pop('show',None)
p.save(SUP/'all-slides.pptx')
fonts=SUP/'fonts';fonts.mkdir(exist_ok=True)
for family in ['Noto Sans Math','DejaVu Sans']:
    font=Path(subprocess.check_output(['fc-match','-f','%{file}',family],text=True));shutil.copy2(font,fonts/font.name)
(SUP/'fonts.conf').write_text('''<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>/review/support/fonts</dir><cachedir>/output/font-cache</cachedir><alias><family>Arial</family><prefer><family>Liberation Sans</family></prefer></alias><alias><family>Georgia</family><prefer><family>Liberation Serif</family></prefer></alias><alias><family>Cambria Math</family><prefer><family>Noto Sans Math</family><family>Liberation Serif</family></prefer></alias></fontconfig>''')
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-e','FONTCONFIG_FILE=/review/support/fonts.conf','-v',f'{PROJECT}:/input:ro','-v',f'{HERE}:/review:ro','-v',f'{RENDER}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/review/support/native-show.pptx','/review/support/all-slides.pptx']
r=subprocess.run(cmd,capture_output=True,text=True,timeout=240);(SUP/'render.log').write_text(r.stdout+r.stderr);r.check_returncode()
shutil.copy2(RENDER/'native-show.pdf',RENDER/(SOURCE.stem+'.pdf'))
subprocess.run(['pdftoppm','-scale-to','2000','-png',str(RENDER/'all-slides.pdf'),str(RENDER/'slide')],check=True,timeout=180)
imgs=sorted(RENDER.glob('slide-*.png'),key=lambda p:int(p.stem.split('-')[-1]));assert len(imgs)==43
for row,path in zip(rows,imgs):
    webp=path.with_suffix('.webp')
    with Image.open(path) as im:im.save(webp,'WEBP',lossless=True,method=6);row['image_size']=list(im.size)
    row['image']=str(webp)
for off in range(0,len(imgs),4):
    sheet=Image.new('RGB',(1920,1160),'#e7ebeb');d=ImageDraw.Draw(sheet)
    for j,path in enumerate(imgs[off:off+4]):
        im=Image.open(path);im.thumbnail((945,535));x=j%2*960;y=j//2*580;sheet.paste(im,(x,y+30));row=rows[off+j];d.text((x+12,y+8),f"File slide {row['physical']} — "+('presentation '+str(row['show_position']) if row['visible'] else 'HIDDEN BACKUP'),fill='black')
    sheet.save(RENDER/f'contact-{off//4+1:02}.png')
checks=[]
def ck(name,ok,detail=None):checks.append({'check':name,'pass':bool(ok),'details':detail})
for file,count in [(RENDER/(SOURCE.stem+'.pdf'),37),(RENDER/'all-slides.pdf',43)]:
    info=subprocess.check_output(['pdfinfo',str(file)],text=True);m=re.search(r'Pages:\s+(\d+)',info);ck(file.name+' page count',m is not None and int(m.group(1))==count)
raw=subprocess.check_output(['pdftotext','-raw',str(RENDER/'all-slides.pdf'),'-'],text=True).split('\f')
def norm(t):return re.sub(r'\s+','',t).replace('ﬁ','fi').replace('ﬂ','fl').replace('\u00ad','').replace('•','').replace('|','')
missing=[{'physical':row['physical'],'text':t} for row in rows for t in row['text'] if norm(t) not in norm(raw[row['physical']-1])]
ck('All native slide text survives PDF export',not missing,missing)
ck('Original latest deck unchanged',sha256(SOURCE.read_bytes()).hexdigest()==digest)
result={'source':str(SOURCE),'source_sha256':digest,'notes_count':0,'total':43,'visible':37,'hidden':6,'main_pdf':str(RENDER/(SOURCE.stem+'.pdf')),'all_pdf':str(RENDER/'all-slides.pdf'),'font_substitutions':{'Arial':'Liberation Sans','Georgia':'Liberation Serif','Cambria Math':'Noto Sans Math','file_slide_11_subscript_j_formula':'DejaVu Sans (preview copy only; source characters unchanged)'},'rows':rows,'checks':checks}
(SUP/'deck-inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:result[k] for k in ['source','notes_count','total','visible','hidden','checks']},indent=2,ensure_ascii=False))
if not all(x['pass'] for x in checks):raise SystemExit(1)
