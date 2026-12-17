"""Exercise the actual standalone guide offline in Chromium at real viewport sizes."""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal as D
from urllib.parse import urlparse,unquote
import json,re,shutil,subprocess,sys
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
SUP=Path(__file__).resolve().parent;ROOT=SUP.parents[1];PAGE=ROOT/'siheon-concepts.html'
checks=[]
def check(name,result):
    checks.append({'check':name,'pass':bool(result)})
    if not result:raise AssertionError(name)

def main():
    raw=PAGE.read_text();soup=BeautifulSoup(raw,'html.parser')
    build=json.loads((SUP/'build-receipt.json').read_text());source=json.loads((SUP/'siheon-slides.json').read_text())
    check('Exactly the current five Siheon-owned slides',[s['physical'] for s in source['slides']]==[16,17,18,19,20])
    check('Presentation input is unchanged',sha256(Path(source['source']).read_bytes()).hexdigest()==source['sha256'])
    check('Five main concept sections',all(soup.select_one('#'+key) for key in ['mechanism','inputs','sensitivity','evidence','consumers']))
    check('All explicit LaTeX was rendered',not re.search(r'\\\[|\\\(',soup.get_text()))
    check('No LaTeX error fallback',not soup.select('.katex-error'))
    wrappers=soup.select('[data-tex]')
    check('Every formula preserves its source and accessible MathML',len(wrappers)==build['math_expressions'] and all(w.select_one('annotation').get_text()==w['data-tex'] and w.select_one('math') for w in wrappers))
    check('One complete HTML, with no external script/style/image dependency',not soup.select('script[src],link[rel="stylesheet"],img[src],iframe,video,audio'))
    css_urls=re.findall(r'url\([\"\']?([^\)\"\']+)',soup.style.get_text())
    check('All mathematical fonts embedded as data',len(css_urls)==build['embedded_woff2_fonts'] and all(u.startswith('data:font/woff2;base64,') for u in css_urls))
    ids=[t['id'] for t in soup.select('[id]')]
    check('Unique anchor IDs',len(ids)==len(set(ids)))
    links=[]
    for anchor in soup.select('a[href]'):
        h=anchor['href'];p=urlparse(h)
        if h.startswith('#'):links.append(p.fragment in ids)
        elif p.scheme=='file':links.append(Path(unquote(p.path)).exists())
        elif not p.scheme:links.append((ROOT/unquote(p.path)).exists())
    check('All local source links and navigation targets exist',all(links))
    expected={'baseline':'0.12','departures':'0.06','diversion':'0.06','contribution':'0.06','weight':'0.072'}
    for row in build['worked_examples']:
        fee=(1-D(row['a']))*D(row['m'])*D(row['L'])*D(row['d'])
        check('Independent decimal arithmetic: '+row['key'],fee==D(row['fee'])==D(expected[row['key']]))
    check('Toy and evidence boundaries are visible','Invented teaching example—not an AT&T estimate.' in soup.get_text() and '71% make the wholesale increment zero' in soup.get_text() and 'Before versus after is not the same as with versus without.' in soup.get_text())
    citation_run=subprocess.run([sys.executable,'/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py','--ledger',str(SUP/'sources-ledger.json'),'verify',str(SUP/'citation-projection.md'),'--strict','--evidence'],text=True,capture_output=True)
    check('Citation identifiers, source list and retained exact evidence verify',citation_run.returncode==0)
    check('No unresolved citation placeholders',not soup.select('cite[data-source]') and len(soup.select('.source-register li'))==7)
    browser_results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for width,height in [(1280,960),(768,1024),(390,844),(320,800)]:
            context=browser.new_context(viewport={'width':width,'height':height},offline=True)
            page=context.new_page();errors=[];network=[]
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('request',lambda request:network.append(request.url) if request.url.startswith(('http:','https:')) else None)
            page.goto(PAGE.as_uri(),wait_until='networkidle');page.evaluate('document.fonts.ready')
            page.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=true)')
            page.evaluate('document.fonts.ready')
            check(f'{width}px: offline page has no script errors or external requests',not errors and not network)
            check(f'{width}px: no full-page horizontal overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'))
            check(f'{width}px: maths font loads',page.evaluate('document.fonts.check("19px KaTeX_Main") && document.fonts.check("italic 19px KaTeX_Math") && ![...document.fonts].some(f=>f.status==="error")'))
            for key,value in expected.items():
                page.locator('[data-case="'+key+'"]').click()
                check(f'{width}px: {key} button selects the correct worked result',page.locator('.scenario:visible').count()==1 and page.locator('#case-'+key).is_visible() and page.locator('#case-'+key+' .result').inner_text()==f'Fee increment: ${value} per rival subscriber for the month.' and page.locator('[aria-pressed="true"]').count()==1)
            page.locator('[data-case="baseline"]').click()
            math_overflow=page.locator('.math-display:visible').evaluate_all('(nodes)=>nodes.filter(n=>n.scrollWidth>n.clientWidth+1).map(n=>({tex:n.dataset.tex,width:n.clientWidth,scroll:n.scrollWidth}))')
            check(f'{width}px: math stays inside its dedicated scroll container',page.locator('.math-display:visible').evaluate_all('(nodes)=>nodes.every(n=>n.getBoundingClientRect().left>=-1 && n.getBoundingClientRect().right<=innerWidth+1)'))
            check(f'{width}px: every displayed equation fits without horizontal scrolling',not math_overflow)
            page.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=false)')
            page.locator('#sensitivity details summary').focus();page.keyboard.press('Enter')
            check(f'{width}px: deeper explanation opens with keyboard',page.locator('#sensitivity details').evaluate('(n)=>n.open'))
            page.keyboard.press('Enter')
            page.locator('header .citation').click()
            check(f'{width}px: source citation reveals its supporting source',page.locator('#sources details').evaluate('(n)=>n.open') and page.locator('#source-7').is_visible())
            page.locator('details').evaluate_all('(nodes)=>nodes.forEach(n=>n.open=false)')
            if width==1280:
                page.evaluate('scrollTo(0,0)');page.screenshot(path=str(SUP/'desktop-opening.png'))
                page.locator('.worked-example').screenshot(path=str(SUP/'desktop-worked-example.png'))
                page.locator('#evidence').screenshot(path=str(SUP/'desktop-evidence.png'))
            if width==390:
                page.locator('.worked-example').scroll_into_view_if_needed();page.screenshot(path=str(SUP/'mobile-worked-example.png'))
                page.locator('#inputs .table-wrap').screenshot(path=str(SUP/'mobile-inputs.png'))
            browser_results.append({'width':width,'height':height,'math_local_scroll':math_overflow,'page_errors':errors,'external_requests':network})
            context.close()
        isolated=SUP/'isolated-copy';isolated.mkdir(exist_ok=True);copy=isolated/PAGE.name;shutil.copy2(PAGE,copy)
        context=browser.new_context(offline=True);page=context.new_page();page.goto(copy.as_uri(),wait_until='networkidle');page.evaluate('document.fonts.ready')
        page.locator('[data-case="weight"]').click()
        check('Copied standalone HTML works outside the project with no assets folder',page.locator('#case-weight').is_visible() and page.evaluate('document.fonts.check("19px KaTeX_Main")'))
        context.close();browser.close()
    check('Source deck still unchanged after browser tests',sha256(Path(source['source']).read_bytes()).hexdigest()==source['sha256'])
    receipt={'passed':sum(x['pass'] for x in checks),'total':len(checks),'checks':checks,'browser_tests':browser_results,'output':str(PAGE)}
    (SUP/'verification.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps({'passed':receipt['passed'],'total':receipt['total'],'browser_tests':browser_results,'output':str(PAGE)},indent=2))

if __name__=='__main__':main()
