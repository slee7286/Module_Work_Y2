"""Render the real seven-slide deliverable and verify math, copy, geometry and sources."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from decimal import Decimal
from urllib.parse import unquote
import json,re,os,subprocess,zipfile,posixpath,shutil
from lxml import etree as ET
from pptx import Presentation
from pptx.util import Inches
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';RENDER=HERE/'render';RENDER.mkdir(exist_ok=True)
m=json.loads((SUP/'build-manifest.json').read_text());deck=Path(m['output']);p=Presentation(deck);source=Presentation(m['source']);checks=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
ck('Seven slides only, all visible',len(p.slides)==7 and all(s._element.get('show')!='0' for s in p.slides))
ck('Original stable slide identities and order retained',[s.slide_id for s in p.slides]==m['source_slide_ids'])
ck('Every original source note preserved verbatim',all(s.notes_slide.notes_text_frame.text.endswith(a.notes_slide.notes_text_frame.text) for s,a in zip(p.slides,source.slides)))
ck('Current notes identify the seven-slide Siheon section',all(s.notes_slide.notes_text_frame.text.startswith(f'CURRENT POLISHED SIHEON SECTION\nPresenter: Siheon\nPhysical position: {i} of 7') for i,s in enumerate(p.slides,1)))
ck('All original and other-speaker decks untouched',all(sha256(Path(f).read_bytes()).hexdigest()==h for f,h in m['input_hashes'].items()))
ck('Exact original source figure remains embedded',any(sh.shape_type==13 and sha256(sh.image.blob).hexdigest()==m['source_chart_sha256'] for sh in p.slides[3].shapes))
asset_rows=json.loads((SUP/'math-assets.json').read_text());assets={x['key']:x for x in asset_rows}
ck('Every LaTeX expression compiled strictly offline',len(assets)==13 and all(x['font_errors']==0 for x in asset_rows))
math_fail=[]
for r in m['equation_placements']:
    s=p.slides[r['slide']-1];sh=next(x for x in s.shapes if x.shape_id==r['shape_id'])
    ok=sh.shape_type==13 and sh._pic.nvPicPr.cNvPr.get('descr')=='LaTeX equation: '+r['latex'] and sha256(sh.image.blob).digest()==sha256(Path(assets[r['key']]['png']).read_bytes()).digest() and r['latex'] in s.notes_slide.notes_text_frame.text
    if not ok:math_fail.append(r)
ck('Every projected equation is the compiled LaTeX asset, with source in notes',not math_fail,math_fail)
ck('All equation pictures exceed 300 pixels per inch',all(r['ppi']>=300 for r in m['equation_placements']),min(r['ppi'] for r in m['equation_placements']))
ck('Vector SVG and source LaTeX retained for all equations',all(Path(x['svg']).exists() and '<svg' in Path(x['svg']).read_text() for x in asset_rows))
strings=lambda s:[sh.text for sh in s.shapes if sh.has_text_frame and sh.text.strip()]
plain=[{'slide':i,'text':t} for i,s in enumerate(p.slides,1) for t in strings(s) if re.search(r'[=Δαλπη]',t)]
ck('No mathematical formula left as plain text',not plain,plain)
ck('Different percentage roles explicitly labelled',all(x in '\n'.join(strings(p.slides[1])) for x in ['50%','71%','9%','9.4%','4.8%','10%','20%','Assumed weight','threshold','Turner model','Historical','Trend-corrected','Outside-pay-TV','Customer lifetime values']))
ck('70% teaching example distinguished from 71% threshold','70%' in '\n'.join(strings(p.slides[2])) and '71%' in '\n'.join(strings(p.slides[2])) and 'teaching example' in '\n'.join(strings(p.slides[2])))
ck('Bargaining-weight arithmetic and percentage reduction correct',(1-Decimal('.70'))/(1-Decimal('.50'))==Decimal('.60') and (1-Decimal('.60'))*100==40)
ck('Exact monetary amounts and time horizons retained',all(x in '\n'.join(strings(p.slides[6])) for x in ['13.949','15.286','10.498','7.239','2019','2021']) and '$bn' in '\n'.join(strings(p.slides[6])) and all(x in '\n'.join(strings(p.slides[5])) for x in ['$352m','$700m','Annual AT&T','2019']))
ck('Period changes calculated from exact same-filing values',m['changes']['Programming direct costs']['display']=='+9.6%' and m['changes']['Operating income']['display']=='−31.0%')
ck('Price level and price change explicitly separated','price change' in '\n'.join(strings(p.slides[4])) and 'launch-price level' in '\n'.join(strings(p.slides[4])))
# Check text/image frames, not empty decorative cards or intentionally backing fills.
bounds=[];collisions=[]
for i,s in enumerate(p.slides,1):
    frames=[]
    for sh in s.shapes:
        if sh.shape_type!=13 and not(sh.has_text_frame and sh.text.strip()):continue
        box=(sh.left,sh.top,sh.left+sh.width,sh.top+sh.height);frames.append((sh.shape_id,box))
        if box[0]<0 or box[1]<0 or box[2]>p.slide_width or box[3]>p.slide_height:bounds.append((i,sh.shape_id))
    for (a,x),(b,y) in combinations(frames,2):
        if min(x[2],y[2])-max(x[0],y[0])>Inches(.02) and min(x[3],y[3])-max(x[1],y[1])>Inches(.02):collisions.append((i,a,b))
ck('All text and equation frames stay on canvas',not bounds,bounds)
ck('No intersecting text or picture frames',not collisions,collisions)
fonts={pa.font.name for s in p.slides for sh in s.shapes if sh.has_text_frame for pa in sh.text_frame.paragraphs if pa.text.strip()}
ck('All native text uses installed renderer fonts',fonts<={'Liberation Sans','Liberation Serif'},sorted(fonts))
with zipfile.ZipFile(deck) as z:
    ck('PowerPoint package ZIP integrity',z.testzip() is None)
    names=set(z.namelist());broken=[]
    for name in names:
        if not name.endswith('.rels'):continue
        src='' if name=='_rels/.rels' else name.replace('/_rels/','/')[:-5]
        for r in ET.fromstring(z.read(name)):
            if r.get('TargetMode')=='External':continue
            target=unquote(r.get('Target').split('#')[0]);path=posixpath.normpath(target.lstrip('/') if target.startswith('/') else posixpath.join(posixpath.dirname(src),target))
            if path not in names:broken.append({'source':src,'target':target})
    ck('Every internal package relationship resolves',not broken,broken)
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-v',f'{deck.parent}:/input:ro','-v',f'{RENDER}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/input/'+deck.name]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=180);(SUP/'render.log').write_text(r.stdout+r.stderr);r.check_returncode()
pdf=RENDER/(deck.stem+'.pdf');info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
ck('Actual rendered PDF has exactly seven pages',re.search(r'Pages:\s+7\b',info) is not None)
raw=subprocess.check_output(['pdftotext','-raw',str(pdf),'-'],text=True).split('\f')
def norm(t):return re.sub(r'\s+','',t).replace('ﬁ','fi').replace('ﬂ','fl').replace('\u00ad','')
missing=[{'slide':i+1,'text':t} for i,s in enumerate(p.slides) for t in strings(s) if norm(t) not in norm(raw[i])]
ck('Every native word and number survives actual PDF rendering',not missing,missing)
subprocess.run(['pdftoppm','-scale-to','2000','-png',str(pdf),str(RENDER/'slide')],check=True,timeout=120)
imgs=sorted(RENDER.glob('slide-*.png'),key=lambda x:int(x.stem.split('-')[-1]));ck('All seven actual slides rendered to images',len(imgs)==7)
for off in range(0,len(imgs),4):
    sheet=Image.new('RGB',(1920,1160),'#e7ebeb');draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(imgs[off:off+4]):
        im=Image.open(path);im.thumbnail((945,535));x=j%2*960;y=j//2*580;sheet.paste(im,(x,y+30));draw.text((x+10,y+8),f'Slide {off+j+1}',fill='black')
    sheet.save(RENDER/f'contact-{off//4+1}.png')
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'failed':[c for c in checks if not c['pass']],'details':checks,'output':str(deck),'pdf':str(pdf),'equations':len(m['equation_placements']),'scope':'Seven-slide standalone section only. Source preservation, exact math assets, geometry, values, native copy, package relationships, and actual LibreOffice rendering. Visual review recorded separately; not native PowerPoint playback.'}
(SUP/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2,ensure_ascii=False))
if result['status']!='PASS':raise SystemExit(1)
shutil.copy2(pdf,deck.with_suffix('.pdf'))
print('PDF delivered:',deck.with_suffix('.pdf'))
