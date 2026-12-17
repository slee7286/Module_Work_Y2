"""Read back the delivered files; compare untouched source parts and visuals."""
import base64
import json
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

from build_decks import OUT, BASE, BASE_SHA, INTEGRATED, STANDALONE, BRIEF, FIGURES
from build_reader import SUP, REVIEW, preview
from copy_figures import SLIDE_CROPS, PAPER_CROP, deck_crop
from section_e import SLIDES, SHORT

REF = BASE.with_name('V7_Merit_Aid_DiD.pptx')
assert sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
assert sha256(REF.read_bytes()).hexdigest() == '654c47a5f1d23f01827dcb7525ac2a7fc7586ee60b359b626be9f4649a73da89'
base, full, own = (Presentation(p) for p in (BASE, INTEGRATED, STANDALONE))
assert [len(p.slides) for p in (base,full,own)] == [62,62,11]
source_parts = set()
rel_parts = set()
for ix, s in enumerate(full.slides,1):
    assert s.slide_id == base.slides[ix-1].slide_id
    assert s._element.get('show') == base.slides[ix-1]._element.get('show')
    if 45<=ix<=55:
        source_parts.update(str(p.partname).lstrip('/') for p in (s.part,s.notes_slide.part))
        part = str(s.part.partname).lstrip('/')
        folder,name = part.rsplit('/',1)
        rel_parts.add(f'{folder}/_rels/{name}.rels')
with ZipFile(BASE) as a, ZipFile(INTEGRATED) as b, ZipFile(STANDALONE) as c:
    assert set(a.namelist()) <= set(b.namelist()) and b.testzip() is None and c.testzip() is None
    added = set(b.namelist())-set(a.namelist())
    assert len(added)==10 and all(f.startswith('ppt/media/') and f.endswith('.png') for f in added)
    assert {f for f in a.namelist() if a.read(f)!=b.read(f)}==source_parts | rel_parts

copied = {45:'Group slide 28', 46:'Group slide 26', 48:'Group slide 43', 50:'Supplement Figure S3'}
generated = [r[0] for r in SLIDES if r[0] not in copied]
assert (FIGURES/'R-version.txt').read_text().startswith('R version 4.5.0')
with pymupdf.open(SUP/'Metrics Draft Pres.pdf') as pdf:
    for i,(src,region) in SLIDE_CROPS.items():
        assert (FIGURES/f'slide-{i}.png').read_bytes() == deck_crop(pdf[src-1],region)
assert (FIGURES/'slide-46.png').read_bytes() == next(s.image.blob for s in base.slides[25].shapes if s.shape_type==MSO_SHAPE_TYPE.PICTURE)
with pymupdf.open(BASE.with_name('Supp. Materials.pdf')) as pdf:
    assert (FIGURES/'slide-50.png').read_bytes() == pdf[7].get_pixmap(clip=pymupdf.Rect(PAPER_CROP),dpi=600,alpha=False).tobytes('png')

visible, hidden, time, words = [], [], 490, 0
clean = lambda text: re.sub(r'\s+', ' ', text.strip())
with (pymupdf.open(SUP/'Metrics Draft Pres.pdf') as original,
      pymupdf.open(SUP/(INTEGRATED.stem+'.pdf')) as revised,
      pymupdf.open(SUP/(STANDALONE.stem+'.pdf')) as standalone,
      pymupdf.open(REVIEW) as pdf):
    assert [len(p) for p in (original,revised,standalone,pdf)] == [62,62,11,11]
    unchanged=[i for i in range(62) if not 44<=i<=54]
    assert all(original[i].get_pixmap().samples==revised[i].get_pixmap().samples for i in unchanged)
    for j, (i,num,title,_,_,bits,take,seconds,script,sources,detail) in enumerate(SLIDES):
        a,b = full.slides[i-1],own.slides[j]
        assert (a._element.get('show')=='0')==(b._element.get('show')=='0')==(seconds==0)
        an,bn=(s.notes_slide.notes_text_frame.text for s in (a,b))
        assert an==bn and all(x in an for x in (script,sources,detail,str(i)))
        assert title in [s.text for s in a.shapes if s.has_text_frame]
        pos = lambda t:f'{t//60}:{t%60:02d}'
        if seconds:
            visible.append(i)
            words += len(script.split())
            assert f'{pos(time)}–{pos(time+seconds)} (target {seconds} s)' in an
        else:
            hidden.append(i)
        time+=seconds
        rd=pdf[j]; tx=clean(rd.get_text()); sp=standalone[j]; p=revised[i-1]
        assert sp.get_text()==p.get_text()==rd.get_text()
        assert sp.get_pixmap().samples==p.get_pixmap().samples==rd.get_pixmap().samples
        for slide in (a,b):
            img, = (s for s in slide.shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE)
            assert img.image.blob == (FIGURES/f'slide-{i}.png').read_bytes(),i
            iw,ih=img.image.size
            assert abs(img.width/img.height-iw/ih)<1e-5
            assert min(iw*914400/img.width,ih*914400/img.height)>290
            assert img._element.find(qn('p:nvPicPr')).find(qn('p:cNvPr')).get('descr')==take
        assert len(rd.get_image_info()) == 1, i  # count images painted on this page, not shared PDF resources
        for x in [num,title,BRIEF[i]]:
            assert clean(x) in tx, (i,x,tx)
        assert '\ufffd' not in tx
        lines=[(ln['bbox'],''.join(s['text'] for s in ln['spans'])) for block in rd.get_text('dict')['blocks'] if block['type']==0 for ln in block['lines']]
        tbox, _ = next((ln for ln in lines if ln[1]==title))
        assert tbox[3]<1.75*72, (i,tbox)
        assert all(0<=r[0]<r[2]<=rd.rect.width and 0<=r[1]<r[3]<=rd.rect.height for r, _ in lines)
    assert hidden==[50,55] and len(visible)==9 and time==655

with sync_playwright() as pw, pymupdf.open(REVIEW) as pdf:
    browser=pw.chromium.launch()
    context=browser.new_context(offline=True,viewport={'width':1440,'height':925},accept_downloads=True)
    page=context.new_page(); errors=[]; remote=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:remote.append(r.url) if urlsplit(r.url).scheme in ('https','http') else None)
    page.goto((OUT/'index.html').as_uri())
    expect(page.locator('article:visible')).to_have_count(9)
    page.get_by_text('Show the 2 hidden backup slides',exact=True).click()
    expect(page.locator('article:visible')).to_have_count(11)
    for j,row in enumerate(SLIDES):
        i,_,title,_,_,_,_,_,script,_,_=row
        article=page.locator(f'#s{i}'); im=article.locator('img')
        assert im.evaluate('el=>el.decode().then(()=>el.naturalWidth)')==1000
        data=base64.b64decode(im.get_attribute('src').split(',',1)[1]); decoded=Image.open(BytesIO(data))
        assert decoded.tobytes()==preview(pdf[j]).tobytes()
        expect(article.locator('h3')).to_have_text(title)
        expect(article.locator('.spoken')).to_have_text(script)
    assert page.locator('#script').inner_text().count(SHORT.split('\n\n')[0])==1
    for href in page.locator('a').evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))'):
        url=urlsplit(href)
        if url.path: assert (OUT/unquote(url.path)).is_file(),href
        else: assert page.locator('[id="'+url.fragment+'"]').count()==1,href
    for file,text in [(INTEGRATED,'Full revised PowerPoint'),(STANDALONE,'Section E PowerPoint')]:
        with page.expect_download() as dl: page.get_by_role('link',name=text,exact=True).click()
        assert Path(dl.value.path()).read_bytes()==file.read_bytes()
    for w in (1440,768,390,320):
        page.set_viewport_size({'width':w,'height':925})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),w
    page.locator('#s51').scroll_into_view_if_needed()
    page.screenshot(path=SUP/'reader-mobile.png')
    page.set_viewport_size({'width':1440,'height':925})
    page.locator('#s46').scroll_into_view_if_needed()
    page.screenshot(path=SUP/'reader-desktop.png')
    assert not errors and not remote,(errors,remote)
    browser.close()

receipt={'verified':True,'group_slides':62,'changed_slide_positions':[r[0] for r in SLIDES],
         'unchanged_frames_pixel_exact':len(unchanged),'package_members_modified':len(source_parts|rel_parts),
         'visible':visible,'hidden_backups':hidden,'originals_unchanged':2,'rehearsal_seconds':time-490,
         'full_script_words':words,'short_script_words':len(SHORT.split()),'html_previews_verified':11,
         'pasted_figures_byte_exact':11,'copied_from_sources':copied,'r_generated':generated,
         'responsive_widths':[1440,768,390,320]}
(SUP/'verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))