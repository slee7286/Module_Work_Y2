"""Exercise the real offline reader and verify the embedded presentation and models."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlparse
from PIL import Image,ImageChops
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import base64,json,sys,subprocess,re
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ROOT=HERE.parent
TARGET=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE/'index.html'
inv=json.loads((SUP/'deck-inventory.json').read_text());html=TARGET.read_text();soup=BeautifulSoup(html,'html.parser');data=json.loads(soup.select_one('#editionData').string)
checks=[]
def ck(name,ok,details=None):
    checks.append({'check':name,'pass':bool(ok),'details':details})
    print(('PASS ' if ok else 'FAIL ')+name+((': '+str(details)) if not ok else ''))
ck('Exact current filename',data['filename']==Path(inv['source']).name)
ck('Complete source order',[s['physical'] for s in data['slides']]==list(range(1,44)))
ck('37 presentation slides and six backups',sum(s['visible'] for s in data['slides'])==37 and len(data['slides'])==43 and data['hidden']==6)
ck('All source transcriptions preserved',[s['text'] for s in data['slides']]==[s['text'] for s in inv['rows']])
ck('Zero invented source speaker notes',inv['notes_count']==0 and not any(s.get('notes') for s in data['slides']))
for name,key in [('Original PowerPoint','downloadPptx'),('Main-show PDF','downloadPdf')]:
    raw=base64.b64decode(soup.select_one('#'+key)['href'].split(',',1)[1]);source=Path(inv['source']) if key=='downloadPptx' else Path(inv['main_pdf'])
    ck(name+' download is byte-for-byte verified',sha256(raw).digest()==sha256(source.read_bytes()).digest())
    if key=='downloadPdf':
        path=SUP/'embedded-download.pdf';path.write_bytes(raw);info=subprocess.check_output(['pdfinfo',str(path)],text=True);ck('Embedded PDF has exactly 37 pages',bool(re.search(r'Pages:\s+37\b',info)))
pixel_errors=[]
for row,s in zip(inv['rows'],data['slides']):
    raw=base64.b64decode(s['image'].split(',',1)[1]);png=Path(row['image']).with_suffix('.png')
    from io import BytesIO
    a=Image.open(png).convert('RGB');b=Image.open(BytesIO(raw)).convert('RGB')
    if a.size!=b.size or ImageChops.difference(a,b).getbbox() is not None:pixel_errors.append(row['physical'])
ck('All 43 embedded previews are pixel-identical to their actual renders',not pixel_errors,pixel_errors)
ids=[x['id'] for x in soup.select('[id]')];ck('No duplicate static HTML identifiers',len(ids)==len(set(ids)))
bad=[]
for a in soup.select('a[href]'):
    href=a['href']
    if href.startswith('#') and href[1:] not in ids:bad.append(href)
    elif not href.startswith(('#','data:')) and urlparse(href).scheme not in ['http','https']:bad.append(href)
ck('All internal/source links have valid targets',not bad,bad)
ck('No external fonts, styles, scripts or images required',not soup.select('script[src],link[rel=stylesheet],img[src^="http"],iframe') and not re.search(r'url\([\"\']?(?:https?:|\.\.?/)',str(soup.select_one('style'))))
ck('No stale arbitration continuation',all('(8, 85)' not in x['html'] and '(10, 90) → (10, 90)' not in x['html'] for x in data['offers']))
ck('Arbitration continuation exactly matches current source',data['offers'][3]['key']=='arbitration' and '(5, 85)' in data['offers'][3]['html'])
ck('All 43 reader annotations are present',all(s['message'].strip() for s in data['slides']))
ck('Review quotes appear verbatim in the cited current slides',all(r['quote'] in '\n'.join(data['slides'][r['quote_slide']-1]['text']) for r in data['review']))
independent=json.loads((SUP/'independent-review.json').read_text())
ck('Independent audit covers this exact source version',independent['source_sha256']==inv['source_sha256'])
review_map={'IR01':'review-diversion','IR02':'review-lifetime','IR03':'review-departures','IR04':'review-assumptions','IR05':'review-threshold','IR06':'review-pass-through','IR07':'review-repetition','IR08':'review-coverage','IR09':'review-expiry','IR10':'review-notes'}
by_id={r['id']:r for r in data['review']}
ck('All independent audit findings have an explicit current-slide review entry',all(review_map.get(r['id']) in by_id and set(r['physical_slides']).issubset(by_id[review_map[r['id']]]['slides']) for r in independent['items']))
network=[];errors=[];layout=[];math_errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':1440,'height':1000},offline=True,reduced_motion='reduce')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:network.append(r.url) if urlparse(r.url).scheme in ['http','https'] else None)
    page.goto(TARGET.as_uri(),wait_until='load');page.evaluate('document.fonts.ready');page.wait_for_function('window.a6Reader && document.getElementById("slideImage").naturalWidth===2000')
    ck('Offline viewer opens the current 37-slide show',page.evaluate('a6Reader.scopeCount===37 && a6Reader.current===1'))
    ck('Review controls are collapsed by default',page.locator('#reviewPanel').is_hidden())
    ck('Exactly 37 thumbnails are visible initially',page.locator('#thumbnails li:visible').count()==37)
    for button,expected in [('downloadPptx',Path(inv['source'])),('downloadPdf',Path(inv['main_pdf']))]:
        with page.expect_download() as download_info:page.locator('#'+button).click()
        download=download_info.value;downloaded=SUP/('browser-download'+expected.suffix);download.save_as(downloaded)
        ck(button+' works in the actual browser',sha256(downloaded.read_bytes()).digest()==sha256(expected.read_bytes()).digest() and download.suggested_filename==expected.name)
    page.screenshot(path=str(HERE/'render/reader-desktop.png'),full_page=False)
    page.locator('#stage').focus();page.keyboard.press('ArrowRight');ck('Keyboard navigation advances the actual slide',page.evaluate('a6Reader.current===2'))
    page.locator('#stage').focus();page.keyboard.press('End');ck('Keyboard End reaches final source slide 43',page.evaluate('a6Reader.current===43'))
    page.locator('#slideSearch').fill('arbitration');expected=sum('arbitration' in ' '.join([s['title'],*s['text'],s['message']]).lower() for s in data['slides'] if s['visible']);ck('Search matches the complete current text and notes',page.evaluate('a6Reader.matchCount')==expected)
    page.locator('#slideSearch').fill('zzzz-no-matching-slide');ck('Empty search is handled without stale visible slides',page.locator('#noMatches').is_visible() and page.locator('#stage').is_hidden())
    page.locator('#slideSearch').fill('');page.locator('#reviewToggle').click();page.locator('#backups').check();ck('Backups are opt-in and expose all 43 source slides',page.evaluate('a6Reader.scopeCount===43') and page.locator('#thumbnails li:visible').count()==43)
    for s in data['slides']:
        page.evaluate('(n)=>a6Reader.jump(n)',s['physical']);page.wait_for_function('(n)=>a6Reader.current===n && document.getElementById("slideImage").complete && document.getElementById("slideImage").naturalWidth===2000',arg=s['physical'])
        if page.locator('#slideTitle').inner_text()!=s['title']:errors.append('Wrong title on '+str(s['physical']))
    ck('Every one of 43 slides can be selected and decoded',not errors,errors)
    for group,panel,items in [('offerButtons','offerPanel',data['offers']),('retailButtons','retailPanel',data['retail']),('feeButtons','feePanel',data['fee'])]:
        for x in items:
            page.locator(f'#{group} button[data-value="{x["key"]}"]').click()
            # Compare DOM-normalised markup: MathML mspace elements gain a
            # closing tag when Chromium serialises KaTeX's self-closing XML.
            ck(group+' case '+x['key'],page.locator('#'+panel).evaluate('(el,expected)=>{const tmp=document.createElement("div");tmp.innerHTML=expected;return el.innerHTML===tmp.innerHTML}',x['html']))
    page.locator('#offerButtons button[data-value=arbitration]').click();ck('Current arbitration matrix displays all four rejection cells',sum(t.strip()=='(5, 85)' for t in page.locator('#offerPanel td').all_inner_texts())==4)
    page.locator('#retailButtons button[data-value="4"]').click();ck('Retail equilibrium remains (8,10), not (10,10)','(8, 10)' in page.locator('#retailPanel .result').inner_text())
    page.locator('#feeButtons button[data-value=weight]').click();ck('Weight sensitivity gives $0.072 monthly', '$0.072' in page.locator('#feePanel .result').inner_text())
    page.evaluate('a6Reader.jump(32)');page.locator('#zoomSlide').click();ck('Full-resolution zoom opens',page.locator('#zoomDialog').is_visible());page.locator('#closeZoom').click()
    page.locator('#fullScreen').click();page.wait_for_timeout(150);ck('Fullscreen works or safely opens zoom',page.evaluate('Boolean(document.fullscreenElement)||document.getElementById("zoomDialog").open'))
    page.evaluate('async()=>{if(document.fullscreenElement)await document.exitFullscreen();if(document.getElementById("zoomDialog").open)document.getElementById("zoomDialog").close()}')
    first_review=data['review'][0]['id'];page.locator(f'[data-reviewed="{first_review}"]').check();page.locator('#reviewToggle').click();page.reload(wait_until='load');page.wait_for_function('window.a6Reader');ck('Review mode and checkmarks persist on this browser',page.locator('#reviewPanel').is_hidden() and page.locator('#reviewCount').inner_text()==str(len(data['review'])-1))
    page.locator('#reviewToggle').click();page.locator('#resetReview').click();page.locator('#reviewToggle').click()
    for width in [1440,768,390,320]:
        page.set_viewport_size({'width':width,'height':950});page.evaluate('document.fonts.ready')
        for model in ['offerButtons','retailButtons','feeButtons']:
            for button in page.locator('#'+model+' button').all():
                button.click();bad=page.locator('.eq:visible').evaluate_all('(xs)=>xs.filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>({tex:e.dataset.tex,width:e.clientWidth,needed:e.scrollWidth}))');math_errors.extend([{'viewport':width,'equation':x} for x in bad])
        for s in data['slides']:
            if s['physical'] in [9,11,13,16,25,31,32,33]:
                page.evaluate('(n)=>{a6Reader.jump(n);document.getElementById("transcriptDetails").open=true}',s['physical']);bad=page.locator('.eq:visible').evaluate_all('(xs)=>xs.filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>({tex:e.dataset.tex,width:e.clientWidth,needed:e.scrollWidth}))');math_errors.extend([{'viewport':width,'slide':s['physical'],'equation':x} for x in bad])
        if page.evaluate('document.documentElement.scrollWidth>innerWidth+2'):layout.append(width)
        page.evaluate('document.getElementById("transcriptDetails").open=false');page.evaluate('a6Reader.jump(32)')
        if page.locator('#reviewPanel').is_visible():page.locator('#reviewToggle').click()
        page.evaluate('window.scrollTo(0,0)')
        if width in [390,1440]:page.screenshot(path=str(HERE/f'render/reader-{width}.png'),full_page=False)
    ck('No horizontal page overflow at 1440,768,390,320 pixels',not layout,layout)
    ck('All authored and source-view equations fit without horizontal scrolling',not math_errors,math_errors)
    ck('No external network requests',not network,network)
    ck('No browser JavaScript errors',not errors,errors)
    page.set_viewport_size({'width':1440,'height':1000});page.locator('#models').scroll_into_view_if_needed();page.screenshot(path=str(HERE/'render/reader-models-desktop.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('#model-fee').scroll_into_view_if_needed();page.screenshot(path=str(HERE/'render/reader-fee-mobile.png'))
    page.locator('#figures').scroll_into_view_if_needed();page.screenshot(path=str(HERE/'render/reader-figures-mobile.png'))
    page.locator('#reviewToggle').click();page.locator('#reviewPanel').scroll_into_view_if_needed();page.screenshot(path=str(HERE/'render/reader-review-mobile.png'))
    browser.close()
ck('Original presentation still unchanged',sha256(Path(inv['source']).read_bytes()).hexdigest()==inv['source_sha256'])
receipt={'target':str(TARGET),'checks':checks,'passed':sum(x['pass'] for x in checks),'failed':sum(not x['pass'] for x in checks),'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL'}
(SUP/('verification-canonical.json' if TARGET==ROOT/'index.html' else 'verification.json')).write_text(json.dumps(receipt,indent=2))
print(json.dumps({'status':receipt['status'],'passed':receipt['passed'],'failed':receipt['failed']},indent=2))
if receipt['failed']:raise SystemExit(1)
