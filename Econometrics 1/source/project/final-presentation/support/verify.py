from pathlib import Path
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
import base64, json, re
import pymupdf
from pptx import Presentation
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
root = here.parent
file = root/'index.html'
prs = Presentation(root/'A6-Econometrics-1-Final.pptx')
manifest = json.loads((here/'slide-map.json').read_text())
shown = Counter()
for i,(s,d) in enumerate(zip(prs.slides,manifest,strict=True),1):
    assert d['i']==i and (s._element.get('show')=='0')==d['hidden']
    assert d['title'] in [shape.text for shape in s.shapes if shape.has_text_frame]
    notes = f"{d['who']} · {d['time']}\nCue: {d['cue']}\n\n{d['script']}\n\nSource: {d['source']}"
    assert s.notes_slide.notes_text_frame.text == notes
    if not d['hidden']: shown[d['who']]+=d['seconds']
assert sum(shown.values())==600 and list(shown.values())==[120]*5
with ZipFile(root/'A6-Econometrics-1-Final.pptx') as z: assert z.testzip() is None
main=pymupdf.open(root/'A6-Econometrics-1-Final.pdf'); all_=pymupdf.open(here/'all-slides.pdf')
assert len(main)==10 and len(all_)==14
assert all(a.get_pixmap().samples == b.get_pixmap().samples for a,b in zip(main,all_))
for d,p in zip(manifest,all_,strict=True):
    assert d['title'] in p.get_text(),(d['title'],p.get_text())
    assert '\ufffd' not in p.get_text()
assert all(v in main[5].get_text() for v in ['2.079','0.351','380 / 95','+1.39 to +2.77 pp'])
assert all(v in main[3].get_text() for v in ['α','λ','β','ε','×'])
protected=json.loads((here/'input-sha256.json').read_text())
assert all(sha256(Path(f).read_bytes()).hexdigest()==h for f,h in protected.items())

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1440,'height':1000},reduced_motion='reduce')
    page=context.new_page(); errors=[]; network=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.goto(file.as_uri()); page.evaluate('document.fonts.ready.then(() => true)')
    l=page.locator
    expect(l('#slide-list button')).to_have_count(10); expect(l('#slide-pos')).to_have_text('1 / 10 shown')
    page.get_by_role('button',name='Next slide').click(); expect(l('#notes-title')).to_have_text(manifest[1]['title'])
    page.keyboard.press('ArrowLeft'); expect(l('#notes-title')).to_have_text(manifest[0]['title'])
    l('#slide-search').fill('clustered standard error'); assert 0 < l('#slide-list button').count() < 10
    l('#slide-search').fill('no-result_123_zz'); expect(l('#empty')).to_be_visible(); expect(l('#notes')).to_be_hidden()
    l('#slide-search').fill(''); expect(l('#notes')).to_be_visible()
    l('#show-backups').check(); expect(l('#slide-list button')).to_have_count(14)
    for d in manifest:
        l('#slide-list button').nth(d['i']-1).click()
        image = l('#slide-img')
        assert image.evaluate('(im)=>im.decode().then(()=>im.naturalWidth)')==1641
        decoded=base64.b64decode(image.get_attribute('src').split(',',1)[1]); f=here/'render'/f"slide-{d['i']:02}.png"
        assert decoded==f.read_bytes()
        expect(l('#notes-title')).to_have_text(d['title']); expect(l('#notes-meta')).to_have_text(f"{d['who']} · {d['time']}")
        assert l('#script').evaluate('(d)=>Array.from(d.children).map(p=>p.textContent).join("\\n\\n")')==d['script']
    l('#show-backups').uncheck(); expect(l('#slide-list button')).to_have_count(10)
    l('#jump').fill('13'); l('#jump').press('Enter'); expect(l('#slide-caption')).to_contain_text('file slide 13')
    page.reload(); expect(l('#slide-caption')).to_contain_text('file slide 13')
    l('#show-backups').uncheck(); expect(l('#slide-list button')).to_have_count(10)
    l('#your-part a[data-go="9"]').click(); expect(l('#notes-title')).to_have_text(manifest[8]['title'])
    l('#fullscreen').click(); page.wait_for_function('Boolean(document.fullscreenElement)')
    page.evaluate('document.exitFullscreen()'); page.wait_for_function('!document.fullscreenElement')
    for tag,ext in [('deck-file','pptx'),('pdf-file','pdf')]:
        with page.expect_download() as dl: l(f'[data-download="{tag}"]').click()
        assert dl.value.suggested_filename==f'A6-Econometrics-1-Final.{ext}'
        assert Path(dl.value.path()).read_bytes()==(root/f'A6-Econometrics-1-Final.{ext}').read_bytes()
    l('#trend').evaluate('el=>{el.value="4";el.dispatchEvent(new Event("input"));}')
    expect(l('#trend-result')).to_have_text('Comparison change: +4 pp. Counterfactual: 10%. DiD: −1 pp.')
    l('#trend').evaluate('el=>{el.value="-1";el.dispatchEvent(new Event("input"));}')
    expect(l('#trend-result')).to_have_text('Comparison change: −1 pp. Counterfactual: 5%. DiD: +4 pp.')
    l('#questions summary').first.click(); expect(l('#questions details').first).to_have_attribute('open','')
    broken=page.evaluate("Array.from(document.querySelectorAll('a[href^=\"#\"]')).map(a=>a.hash).filter(h=>!document.getElementById(h.slice(1)))")
    assert not broken,broken
    assert len(l('.equation math').all())==6
    assert len(set(l('[id]').evaluate_all('(els)=>els.map(e=>e.id)')))==l('[id]').count()
    widths=[1440,768,390,320]
    for w in widths:
        page.set_viewport_size({'width':w,'height':950})
        m=page.evaluate('''() => ({body:document.documentElement.scrollWidth,w:innerWidth,math:[...document.querySelectorAll('.equation .katex-html')].map(i=>[...i.getClientRects()].map(r=>[r.left,r.right]))})''')
        assert m['body']<=m['w'],m
        assert all(a>=-.1 and b<=w+.1 for c in m['math'] for a,b in c),m
    for w,section,label in [(1440,'slides','reader-desktop'),(390,'slides','reader-mobile'),(1440,'your-part','reader-rehearsal'),(390,'iv','reader-math-mobile')]:
        page.set_viewport_size({'width':w,'height':950})
        page.evaluate('(id)=>document.getElementById(id).scrollIntoView()',section)
        l('#slide-img').evaluate('im=>im.decode()')
        page.screenshot(path=here/f'{label}.png')
    page.emulate_media(media='print'); expect(l('.print-slides')).to_be_visible(); expect(l('#notes')).to_be_hidden()
    assert not errors,errors
    assert not network,network
    browser.close()

numeric=json.loads((here/'numeric-checks.json').read_text()); assert round(numeric['beta'],3)==2.079 and round(numeric['se_cluster_xtreg_style'],3)==0.351
out={
 'passed':True,'logical_slides':len(prs.slides),'projection_pages':len(main),
 'hidden_backups':len(all_)-len(main),'planned_seconds_by_speaker':dict(shown),
 'input_hashes_unchanged':len(protected),'embedded_previews_byte_checked':len(manifest),
 'certified_click_downloads':['pptx','pdf'],'responsive_widths':widths,
 'offline_interactions':['sequential and keyboard navigation','search and empty state','backup toggle','file-slide jump','reload persistence','script deep links','fullscreen','worked example extremes','Q&A','print layout'],
 'rendered_main_pages_pixel_identical_to_reader_render_source':len(main),
 'equations':6,'data_recheck':{'beta':numeric['beta'],'clustered_se_xtreg_style':numeric['se_cluster_xtreg_style']},
 'script_words_by_speaker':{sp:sum(len(re.findall(r"\S+",d['script'])) for d in manifest if d['who']==sp) for sp in shown},
 'not_checked':['group R submission was not supplied','no live timed group rehearsal','LMS submission and slot not checked','PowerPoint desktop not used (LibreOffice PDF export)']
}
(here/'verification.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
