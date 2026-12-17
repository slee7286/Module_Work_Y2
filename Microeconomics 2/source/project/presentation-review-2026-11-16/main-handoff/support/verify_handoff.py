"""Validate the whole current pack against actual PPTX, links and a real offline browser."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote,urlsplit
from collections import Counter
from itertools import product
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import markdown
from bs4 import BeautifulSoup
from pptx import Presentation
from playwright.sync_api import sync_playwright

PACK=Path(__file__).resolve().parents[1]
SUPPORT=PACK/'support'
(SUPPORT/'site-verification.json').write_text(json.dumps({'status':'RUNNING','scope':'Verification is in progress; not a passing receipt.'}))
checks=[]
def check(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
spec=json.loads((SUPPORT/'main-blueprint.json').read_text())
manifest=json.loads((SUPPORT/'build-manifest.json').read_text())
prs=Presentation(manifest['output'])
rb=json.loads((SUPPORT/'deck-readback.json').read_text())
expected=['README','MASTER-HANDOFF','EDITING-BRIEF','OUTCOME-AND-CONCLUSIONS','SLIDE-RECONSTRUCTION','MODEL-AND-VISUAL-SPEC','THEORY-EXPLAINED','LECTURE-CONNECTIONS','EVIDENCE-AND-VERIFICATION','SPEAKER-SCRIPTS','RECONCILIATION']
check('Every requested Markdown component exists',all((PACK/(s+'.md')).is_file() for s in expected))
check('Eleven HTML reading pages exist',len(list(PACK.glob('*.html')))==11)
check('Actual deck visible and hidden populations match',[s._element.get('show')=='0' for s in prs.slides]==[False]*20+[True]*39)
check('Exact 59-slide read-back is complete',len(rb)==59 and [x['physical'] for x in rb]==list(range(1,60)))
check('Blueprint speech budgets and handovers are 855 seconds',sum(d['seconds'] for d in spec['main'])+spec['handover_seconds']==855)
for fname in ['SPEAKER-SCRIPTS.md','SLIDE-RECONSTRUCTION.md']:
    text=(PACK/fname).read_text()
    check(fname+' contains every exact current proposed script',all(d['script'] in text for d in spec['main']))
check('Scripts agree with actual PPTX notes',all(d['script'] in prs.slides[i].notes_slide.notes_text_frame.text for i,d in enumerate(spec['main'])))
check('Full reconstruction preserves every text/table read-back',all((block['text'].replace('\n','\n> ') in (PACK/'SLIDE-RECONSTRUCTION.md').read_text()) if block['kind']=='text' else all(c.replace('\n',' / ') in (PACK/'SLIDE-RECONSTRUCTION.md').read_text() for row in block['rows'] for c in row) for s in rb for block in s['blocks']))
master=(PACK/'MASTER-HANDOFF.md').read_text()
check('Full-text Markdown master includes all nine complete chapters',all('chapter-'+s.lower() in master for s in expected if s not in ['README','MASTER-HANDOFF']) and len(master)>sum((PACK/(s+'.md')).stat().st_size for s in expected if s not in ['README','MASTER-HANDOFF'])*.85)
current=[PACK/(s+'.md') for s in expected if s not in ['RECONCILIATION','SLIDE-RECONSTRUCTION','MASTER-HANDOFF']]
stale=[]
patterns=[r'\bR\d{2}\b',r'14:25',r'\(55,\s*0\)',r'\(45,\s*45\)',r'threshold (?:is |of )?50',r'No PPTX is written',r'document-only reconstruction pack']
for p in current:
    for n,line in enumerate(p.read_text().splitlines(),1):
        if any(re.search(pat,line,re.I) for pat in patterns):stale.append(f'{p.name}:{n}: {line[:250]}')
check('Current explanatory chapters contain no obsolete operative proposal tokens',not stale,stale)
check('Matteo owns court result and Siheon owns observed evidence',next(d for d in spec['main'] if d['id']=='M17')['speaker']=='Matteo' and next(d for d in spec['main'] if d['id']=='M15')['speaker']=='Siheon')
preserved=json.loads((SUPPORT/'preservation.json').read_text())
check('Source decks and earlier Markdown preserved',all(sha256(Path(p).read_bytes()).hexdigest()==h for p,h in preserved.items()))
# Execute retail rather than trusting the prose.
matrices={}
for wb in [2,4]:
    def profit(a,b,c):return (a-c)*(13-a+.25*b)
    matrix=[[(profit(a,b,2),profit(b,a,wb)) for b in [8,10]] for a in [8,10]]
    eq=[([8,10][i],[8,10][j]) for i,j in product(range(2),repeat=2) if all(matrix[i][j][0]>=matrix[k][j][0] for k in range(2)) and all(matrix[i][j][1]>=matrix[i][k][1] for k in range(2))]
    matrices[wb]={'matrix':matrix,'eq':eq}
check('Retail equilibria independently computed',matrices[2]['eq']==[(8,8)] and matrices[4]['eq']==[(8,10)],matrices)
check('Markup and timing arithmetic checked',3/(3-1)*4==6 and 3/(3-1)*6==9 and 900-855==45)
model=json.loads((SUPPORT/'model-checks.json').read_text())
check('Arbitration indifference is not suppressed',model['arbitration']['spe']==['Low,AA','Low,RA'] and len(model['arbitration']['ne'])==4)
for name in ['THEORY-EXPLAINED','MODEL-AND-VISUAL-SPEC','LECTURE-CONNECTIONS']:
    t=(PACK/(name+'.md')).read_text()
    check(name+' explains active low offer and arbitration tie',bool(re.search(r'10\s*[,/]\s*90',t)) and 'tie' in t.lower())
for p in (PACK/'assets').glob('tree-*.svg'):ET.parse(p)
check('Four active trees parse',len(list((PACK/'assets').glob('tree-*.svg')))==4)
check('All lecture identities, quotes and page locators passed',json.loads((SUPPORT/'lecture-verification.json').read_text())['status']=='PASS')
check('All local TeX formulas rendered',json.loads((SUPPORT/'math-render.json').read_text())['all_rendered'])
# Resolve every local hyperlink/resource, including reference-style Markdown and HTML fragments.
errors=[];linked=0
for p in list(PACK.glob('*.html'))+list(PACK.glob('*.md')):
    html=p.read_text() if p.suffix=='.html' else markdown.markdown(p.read_text(),extensions=['tables','toc','fenced_code'])
    soup=BeautifulSoup(html,'html.parser')
    ids=[e['id'] for e in soup.find_all(id=True)]
    if p.suffix=='.html' and len(ids)!=len(set(ids)):errors.append({'from':p.name,'duplicate_ids':[x for x,n in Counter(ids).items() if n>1]})
    for e in soup.find_all(['a','img','script','link']):
        href=e.get('href') or e.get('src')
        if not href:continue
        u=urlsplit(href)
        if u.scheme not in ('','file'):continue
        target=Path(unquote(u.path)) if u.scheme=='file' else (p.parent/unquote(u.path)).resolve() if u.path else p
        linked+=1
        if not target.exists():errors.append({'from':p.name,'href':href,'error':'missing target'});continue
        if u.fragment and target.suffix in ['.html','.md']:
            t=target.read_text()
            if target.suffix=='.md':t=markdown.markdown(t,extensions=['toc','tables','fenced_code'])
            target_ids={x['id'] for x in BeautifulSoup(t,'html.parser').find_all(id=True)}
            if unquote(u.fragment) not in target_ids:errors.append({'from':p.name,'href':href,'error':'missing anchor'})
check('Every local document link, resource and fragment resolves',not errors,{'links_checked':linked,'errors':errors})
# Real Chromium, loaded directly as file:// with every network request blocked.
browser_results=[];console=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':1440,'height':1000},offline=True)
    context.route('http://**/*',lambda route:route.abort())
    context.route('https://**/*',lambda route:route.abort())
    page=context.new_page()
    page.on('pageerror',lambda error:console.append(str(error)))
    for p in sorted(PACK.glob('*.html')):
        page.goto(p.as_uri(),wait_until='load')
        page.evaluate('document.fonts.ready')
        page.locator('img').evaluate_all('(els)=>els.forEach(e=>e.loading="eager")')
        page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
        data=page.evaluate('''() => ({width:innerWidth,bodyWidth:document.documentElement.scrollWidth,h1:document.querySelectorAll('h1').length,brokenImages:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),mathErrors:document.querySelectorAll('.katex-error').length})''')
        browser_results.append({'page':p.name,'viewport':'desktop',**data})
        if p.name in ['index.html','theory-explained.html','model-and-visual-spec.html','slide-reconstruction.html']:
            page.screenshot(path=str(SUPPORT/(p.stem+'-desktop.png')),full_page=False)
    page.goto((PACK/'index.html').as_uri())
    page.locator('#search').fill('arbitration')
    search_count=page.locator('#results .result').count()
    check('Offline search returns real chapter sections',search_count>0,search_count)
    page.locator('#results .result a').first.click()
    check('Search result opens correct chapter and anchor',page.url.startswith(PACK.as_uri()) and '#' in page.url,page.url)
    page.goto((PACK/'index.html').as_uri())
    page.locator('#search').fill('zzzzzz_unmatched')
    check('Search has useful empty state','No matching sections' in page.locator('#results').inner_text())
    page.locator('#search').press('Escape')
    check('Escape clears search results',not page.locator('#results').is_visible())
    page.set_viewport_size({'width':390,'height':844})
    for name in ['index.html','model-and-visual-spec.html','theory-explained.html','slide-reconstruction.html','master-handoff.html']:
        page.goto((PACK/name).as_uri())
        data=page.evaluate('() => ({width:innerWidth,bodyWidth:document.documentElement.scrollWidth})')
        browser_results.append({'page':name,'viewport':'mobile',**data})
        if name=='index.html':
            page.locator('.mobile-menu').click()
            check('Mobile chapters toggle works',page.locator('#chapters').is_visible() and page.locator('.mobile-menu').get_attribute('aria-expanded')=='true')
            page.locator('.mobile-menu').click()
            page.screenshot(path=str(SUPPORT/'index-mobile.png'))
    page.set_viewport_size({'width':1440,'height':1000})
    page.goto((PACK/'theory-explained.html').as_uri())
    page.evaluate('document.fonts.ready')
    page.locator('.math-display').first.scroll_into_view_if_needed()
    page.screenshot(path=str(SUPPORT/'theory-equations-desktop.png'))
    page.goto((PACK/'model-and-visual-spec.html').as_uri())
    page.locator('.diagram-gallery').scroll_into_view_if_needed()
    page.screenshot(path=str(SUPPORT/'model-diagram-desktop.png'))
    page.goto((PACK/'theory-explained.html').as_uri())
    page.emulate_media(media='print')
    check('Print mode hides navigation',not page.locator('.rail').is_visible())
    browser.close()
check('All HTML pages render offline without JS errors',not console,console)
check('All rendered images load and math has no errors',all(not r.get('brokenImages') and not r.get('mathErrors') for r in browser_results))
check('Desktop and mobile layouts have no page-wide horizontal overflow',all(r['bodyWidth']<=r['width'] for r in browser_results),browser_results)
receipt={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'failed':[c for c in checks if not c['pass']],'markdown_documents':len(expected),'html_pages':len(list(PACK.glob('*.html'))),'deck_slides':len(prs.slides),'checked_local_links':linked,'browser_results':browser_results,'details':checks,'scope':'Document reconciliation/read-back, internal calculations, local links and actual offline Chromium desktop/mobile. Not new empirical replication, team approval, timed rehearsal or native PowerPoint test.'}
(SUPPORT/'site-verification.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in receipt.items() if k not in ['details','browser_results']},indent=2,ensure_ascii=False))
if receipt['failed']:raise SystemExit(1)
