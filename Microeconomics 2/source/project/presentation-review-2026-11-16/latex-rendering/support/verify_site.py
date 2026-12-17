"""Verify all authored readers, math fonts, source preservation and offline responsive rendering."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit,unquote
from collections import Counter
import json,re
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from latex_math import ROOT,SUP,logical_text,registry,compile_tex,PANELS,REFLOWS
inv=json.loads((SUP/'inventory.json').read_text());checks=[];browser_rows=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
ck('All20 authored HTML readers accounted for',inv['authored_pages']==20 and all((ROOT/r['path']).is_file() for r in inv['pages']))
conservation=[];links=0;broken=[];math_counts={};codes=[]
for r in inv['pages']:
    p=ROOT/r['path'];soup=BeautifulSoup(p.read_text(),'html.parser');original=BeautifulSoup((SUP/'before-html'/r['path']).read_text(),'html.parser')
    if logical_text(soup)!=logical_text(original):conservation.append(r['path'])
    math_counts[r['path']]=len(soup.select('.katex'))
    if soup.select('.katex-error'):broken.append({'from':r['path'],'error':'math parse fallback'})
    ids=[e['id'] for e in soup.find_all(id=True)]
    if len(ids)!=len(set(ids)):broken.append({'from':r['path'],'error':'duplicate IDs'})
    for e in soup.select('a[href],img[src],link[href],script[src]'):
        href=e.get('href') or e.get('src');u=urlsplit(href)
        if u.scheme not in ['','file']:continue
        links+=1;target=Path(unquote(u.path)) if u.scheme=='file' else (p.parent/unquote(u.path)).resolve() if u.path else p
        if not target.is_file():broken.append({'from':r['path'],'target':str(target)})
        elif u.fragment and target.suffix=='.html' and not BeautifulSoup(target.read_text(),'html.parser').find(id=unquote(u.fragment)):broken.append({'from':r['path'],'target':str(target)+'#'+u.fragment})
    for e in soup.find_all('code'):
        if not e.find_parent('pre') and e.get_text() in registry():codes.append({'page':r['path'],'source':e.get_text()})
ck('Non-math text and original expressions conserved on all20 pages',not conservation,conservation)
ck('All registered inline-code equations are typeset',not codes,codes)
ck('Every advertised local resource/fragment resolves; no duplicate IDs or math errors',not broken,{'checked':links,'errors':broken})
protected=inv['protected_artifacts']+inv.get('protected_markdown',[])+inv.get('protected_source_html',[])+inv.get('protected_standalone_html',[])
damaged=[row['path'] for row in protected if not Path(row['path']).is_file() or sha256(Path(row['path']).read_bytes()).hexdigest()!=row['sha256']]
ck('PowerPoints, PDFs, Markdown and raw source HTML unchanged',not damaged,{'checked':len(protected),'changed':damaged})
# Re-compile the entire inspected registry strictly; HTML never relies on a CDN or runtime TeX.
rules=registry();compile_tex([(r['latex'],bool(r.get('display'))) for r in rules.values()]+[(t,True) for t in REFLOWS.values()]+[(t,True) for group in PANELS.values() for t in group]);ck('Every registered LaTeX expression compiles strictly',True,len(rules))
ck('LaTeX math appears in the worked guide and full theory',math_counts['math-expansion/math-and-sources.html']>10 and math_counts['main-handoff/theory-explained.html']>14,math_counts)
current=BeautifulSoup((ROOT/'math-expansion/index.html').read_text(),'html.parser');ck('Nine slide-equation panels preserve all69 image cards',len(current.select('.latex-panel'))==9 and len(current.select('article.slide'))==69 and len(current.select('article.slide img'))==69)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox']);ctx=browser.new_context(offline=True,viewport={'width':1440,'height':1000});ctx.route('http://**/*',lambda route:route.abort());ctx.route('https://**/*',lambda route:route.abort());page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    for width,height in [(1440,1000),(390,844)]:
        page.set_viewport_size({'width':width,'height':height})
        for r in inv['pages']:
            path=ROOT/r['path'];page.goto(path.as_uri(),wait_until='networkidle');page.evaluate('document.fonts.ready')
            fonts=page.evaluate('''async()=>{if(!document.querySelector('.katex'))return true;const a=await document.fonts.load('20px KaTeX_Main');const b=await document.fonts.load('italic 20px KaTeX_Math');return a.length>0&&b.length>0&&[...a,...b].every(x=>x.status==='loaded')}''')
            state=page.evaluate('''()=>({width:innerWidth,pageWidth:document.documentElement.scrollWidth,math:document.querySelectorAll('.katex').length,errors:document.querySelectorAll('.katex-error').length})''')
            overflows=page.locator('.latex-display,.math-display').evaluate_all('(nodes)=>nodes.filter(n=>n.offsetParent!==null && n.scrollWidth>n.clientWidth+1).map(n=>({tex:n.dataset.latex || n.textContent.slice(0,120),width:n.clientWidth,scroll:n.scrollWidth}))')
            browser_rows.append({'page':r['path'],'viewport':width,'fonts_loaded':fonts,'display_overflow':overflows,**state})
    ck('All20 readers render offline on desktop/mobile without math errors',all(not x['errors'] for x in browser_rows),len(browser_rows))
    ck('Actual local KaTeX main/math fonts load on both viewport sizes',all(x['fonts_loaded'] for x in browser_rows))
    ck('No page-wide horizontal overflow on desktop or mobile',all(x['pageWidth']<=x['width']+1 for x in browser_rows),[x for x in browser_rows if x['pageWidth']>x['width']+1])
    ck('All displayed equations fit without horizontal scrolling',all(not x['display_overflow'] for x in browser_rows),[x for x in browser_rows if x['display_overflow']])
    page.set_viewport_size({'width':1440,'height':1000});page.goto((ROOT/'math-expansion/index.html').as_uri());page.locator('article[id="18"] .latex-panel').scroll_into_view_if_needed();page.evaluate('document.fonts.ready');page.locator('article[id="18"] .latex-panel').screenshot(path=str(SUP/'latex-fee-desktop.png'))
    page.locator('article[id="4"] .latex-panel').scroll_into_view_if_needed();page.locator('article[id="4"] .latex-panel').screenshot(path=str(SUP/'latex-markup-desktop.png'))
    page.locator('article[id="10"] .latex-panel').scroll_into_view_if_needed();page.locator('article[id="10"] .latex-panel').screenshot(path=str(SUP/'latex-retail-desktop.png'))
    page.set_viewport_size({'width':390,'height':844});page.locator('article[id="18"] .latex-panel').scroll_into_view_if_needed();page.locator('article[id="18"] .latex-panel').screenshot(path=str(SUP/'latex-fee-mobile.png'))
    page.goto((ROOT/'main-handoff/theory-explained.html').as_uri());page.evaluate('document.fonts.ready');page.locator('.math-display').first.scroll_into_view_if_needed();page.screenshot(path=str(SUP/'latex-theory-mobile.png'))
    ck('No JavaScript errors',not errors,errors)
    browser.close()
result={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':len(checks),'pages':len(inv['pages']),'math_occurrences':sum(math_counts.values()),'registered_expressions':len(rules),'local_links_checked':links,'protected_files':len(protected),'failed':[x for x in checks if not x['pass']],'details':checks,'browser_results':browser_rows,'scope':'LaTeX strict compilation, exact original-expression/non-math conservation, file preservation, links/fonts and real offline desktop/mobile browser. No changes to the economic model or native slide/PDF math.'}
(SUP/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in result.items() if k not in ['details','browser_results']},indent=2))
if result['failed']:raise SystemExit(1)
