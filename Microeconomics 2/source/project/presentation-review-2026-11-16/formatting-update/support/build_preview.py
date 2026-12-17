"""Publish an offline preview of the formatted slides and their notes."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json,re
from pptx import Presentation
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';m=json.loads((SUP/'build-manifest.json').read_text());v=json.loads((SUP/'verification.json').read_text());p=Presentation(m['output'])
readme='''# Consistent presentation formatting

Current PowerPoint: `'''+m['output']+'''`.

[Open the preview](index.html). It works directly from disk. Each slide has a collapsed notes panel; presenter names and internal references appear there, not on the projected slide. The PowerPoint notes pane contains the same information.

## What changed

- Applied a consistent white, navy and teal design, with serif headings and sans-serif content.
- Harmonised title positions, type sizes, margins, source footers and table styling.
- Enlarged many of the earlier slides' small labels and reflowed dense captions/callouts.
- Removed presenter names and internal slide IDs from all projected content, including the cover roster, running headers, footers, appendix titles and planning-table labels.
- Added presenter and internal-reference metadata to each slide's notes. Preserved the prior scripts and source notes verbatim below that metadata.
- Retained equilibrium/change highlights and original chart image bytes. Kept illustrative-value disclaimers and the forecast's monthly/counterfactual units on screen.

## What did not change

The order and identities of all 66 slides remain unchanged: 20 visible and 46 hidden. The economic values, scripts, sources, arguments and planned talk budget are retained. Replaced personal labels with neutral wording where needed; the original wording is preserved in the corresponding notes. The input deck is unchanged.

## Files

- [Full formatted PowerPoint](../../Group%20Work/'''+quote(Path(m['output']).name)+''')
- [Main-show PDF](render/'''+quote(Path(m['output']).stem+'.pdf')+''')
- [Formatted ending slides only](Formatted%20Ending%20Slides.pptx)
- [Verification receipt](support/verification.json)

All slides were exported and visually reviewed. Package, notes, metadata removal, source-image preservation, table values, slide flags and exported-text checks passed. Native PowerPoint-machine testing and measured rehearsal remain outstanding.
'''
(HERE/'README.md').write_text(readme)
css='''*{box-sizing:border-box}body{margin:0;background:#f6f7f5;color:#20333e;font:18px/1.7 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:42px 26px 80px}h1{font:42px/1.15 Georgia,serif}h2{font:28px/1.25 Georgia,serif;margin:50px 0 18px}a{color:#116d63;overflow-wrap:anywhere}nav{display:flex;gap:22px;flex-wrap:wrap}button,summary{font:inherit;cursor:pointer}button{background:white;border:1px solid #b6c9c3;padding:10px 15px;border-radius:5px;color:inherit}figure{margin:16px 0 55px}img{width:100%;height:auto;display:block;background:white;box-shadow:0 2px 12px #14213d12}details{padding:13px 18px;background:white;border:1px solid #d9dfdf;margin-top:14px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.7 system-ui,sans-serif}small{color:#596575}.intro{max-width:78ch}.backup{display:none}body.show-backups .backup{display:block}@media(max-width:600px){main{padding:26px 16px}h1{font-size:33px}nav a{padding:7px 0}}@media print{button,details,nav{display:none}main{padding:0}figure{break-inside:avoid}}'''
parts=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Formatted presentation</title><style>'+css+'</style></head><body><main><h1>AT&amp;T / Time Warner<br>Formatted presentation</h1><p class="intro">Consistent type, spacing and colours. Presenter names and internal slide references are in notes only. Original economic content and scripts retained.</p><nav><a href="../../Group%20Work/'+quote(Path(m['output']).name)+'">Open PowerPoint</a><a href="render/'+quote(Path(m['output']).stem+'.pdf')+'">Main-show PDF</a><a href="Formatted%20Ending%20Slides.pptx">Ending slides only</a><a href="README.md">Change log</a></nav><p><button id="backups" type="button" aria-expanded="false">Show hidden backups</button> <small>20 main slides · 46 hidden backups</small></p>']
images=sorted((HERE/'render').glob('slide-*.png'),key=lambda f:int(f.stem.split('-')[-1]))
assert len(images)==len(p.slides)
for no,s in enumerate(p.slides,1):
    notes=s.notes_slide.notes_text_frame.text
    parts+=['<section'+(' class="backup"' if no>20 else '')+'><h2>'+('Main slide '+str(no) if no<=20 else 'Hidden backup '+str(no-20))+'</h2><figure><img loading="lazy" src="render/'+images[no-1].name+'" alt="Rendered slide '+str(no)+'"><details><summary>Slide notes</summary><pre>'+escape(notes)+'</pre></details></figure></section>']
parts+=['<script>const b=document.querySelector("#backups");function apply(v){document.body.classList.toggle("show-backups",v);b.setAttribute("aria-expanded",String(v));b.textContent=v?"Hide hidden backups":"Show hidden backups"}apply(localStorage.getItem("formatted-backups")==="true");b.onclick=()=>{const v=!document.body.classList.contains("show-backups");apply(v);localStorage.setItem("formatted-backups",String(v))};</script></main></body></html>']
(HERE/'index.html').write_text(''.join(parts))
import sys
sys.path.insert(0,str(HERE.parent/'latex-rendering/support'))
from latex_math import render_folder as render_latex_math
render_latex_math(HERE)
# Real offline browser exercise, including both viewport sizes and the remembered backup toggle.
checks=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for width,height,name in [(1440,1000,'desktop'),(390,844,'mobile')]:
        page=browser.new_page(viewport={'width':width,'height':height});page.context.set_offline(True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto((HERE/'index.html').as_uri())
        page.evaluate('''async()=>{for(const i of document.images)i.loading='eager';await Promise.all([...document.images].map(i=>i.decode()))}''')
        state=page.evaluate('''()=>({overflow:document.documentElement.scrollWidth>innerWidth+2,broken:[...document.images].filter(i=>!i.naturalWidth).length,notes:document.querySelectorAll('details').length})''')
        page.screenshot(path=str(SUP/('preview-'+name+'.png')))
        page.locator('#backups').click();shown=page.locator('body').get_attribute('class');page.reload();remembered=page.locator('body').get_attribute('class');page.locator('#backups').click()
        checks.append({'viewport':name,'pass':not errors and not state['overflow'] and not state['broken'] and state['notes']==66 and shown=='show-backups' and remembered=='show-backups','state':state,'errors':errors})
    browser.close()
(SUP/'browser-verification.json').write_text(json.dumps({'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':checks},indent=2))
print(json.dumps({'preview':str(HERE/'index.html'),'browser_checks':checks},indent=2))
if not all(x['pass'] for x in checks):raise SystemExit(1)
