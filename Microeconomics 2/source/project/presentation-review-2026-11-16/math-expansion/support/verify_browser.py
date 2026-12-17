"""Exercise the actual offline preview on desktop/mobile, including all local slide images."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';checks=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
pages=sorted(HERE.glob('*.html'));broken=[];links=0
for file in pages:
    soup=BeautifulSoup(file.read_text(),'html.parser')
    for tag,attr in [('a','href'),('img','src')]:
        for el in soup.find_all(tag):
            url=urlsplit(el.get(attr,''));links+=1
            if url.scheme or url.netloc:continue
            target=(file.parent/unquote(url.path)).resolve() if url.path else file
            if not target.is_file():broken.append(str(target))
            elif url.fragment and target.suffix=='.html' and not BeautifulSoup(target.read_text(),'html.parser').find(id=unquote(url.fragment)):broken.append(str(target)+'#'+url.fragment)
ck('Six offline HTML pages',len(pages)==6)
ck('Every advertised local link/image/anchor resolves',not broken,{'checked':links,'broken':broken})
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox']);ctx=browser.new_context(viewport={'width':1440,'height':1000});ctx.set_offline(True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((HERE/'index.html').as_uri());page.wait_for_load_state('load')
    ck('69 actual rendered-slide cards',page.locator('article.slide').count()==69)
    ck('25 main cards visible by default',page.locator('article.slide:visible').count()==25)
    ck('All69 slide images decode offline',page.evaluate('''async()=>{await Promise.all([...document.images].map(async x=>{x.loading='eager';try{await x.decode()}catch(e){}}));return document.images.length===69&&[...document.images].every(x=>x.complete&&x.naturalWidth>0)}'''))
    page.locator('#backups').check();ck('Archived-backup toggle reveals69',page.locator('article.slide:visible').count()==69)
    page.reload();ck('Backup preference survives reload',page.locator('#backups').is_checked() and page.locator('article.slide:visible').count()==69)
    page.locator('#backups').uncheck();page.locator('#search').fill('input')
    m=json.loads((SUP/'build-manifest.json').read_text());expected=sum('input' in r['title'].lower() for r in m['manifest'] if r['visible'])
    ck('Search filters actual slide titles',page.locator('article.slide:visible').count()==expected and page.locator('#count').inner_text()==f'{expected} matching slides')
    page.locator('#search').fill('');page.locator('article[id="18"] > details.notes > summary').click();ck('Current math script opens with sources','Target: 40 seconds' in page.locator('article[id="18"] > details.notes').inner_text() and 'MATH / SOURCE BOUNDARIES' in page.locator('article[id="18"] > details.notes').inner_text())
    page.locator('article[id="18"] > details.notes > summary').click();page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(SUP/'reader-desktop.png'))
    overflow=[]
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':900 if width==1440 else 844})
        for file in pages:
            page.goto(file.as_uri());page.wait_for_load_state('load')
            if not page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'):overflow.append((width,file.name))
    ck('Desktop/mobile layout has no horizontal overflow',not overflow,overflow)
    page.goto((HERE/'index.html').as_uri());page.locator('article[id="18"]').scroll_into_view_if_needed()
    page.locator('article[id="18"] img').evaluate("async x=>{x.loading='eager';await x.decode();await new Promise(requestAnimationFrame)}")
    ck('Actual mobile math image is loaded and has height',page.locator('article[id="18"] img').evaluate('x=>x.complete&&x.naturalWidth>0&&x.getBoundingClientRect().height>150'))
    page.screenshot(path=str(SUP/'reader-mobile.png'))
    ck('No JavaScript page errors',not errors,errors);browser.close()
result={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':len(checks),'links_checked':links,'details':checks,'failed':[x for x in checks if not x['pass']]};(SUP/'browser-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2))
if result['failed']:raise SystemExit(1)
