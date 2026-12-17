"""Exercise the offline update page and verify rendered copy survives PDF export."""
from pathlib import Path
import json,re,subprocess
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support'
checks=[]
def ck(name,value,details=None):checks.append({'check':name,'pass':bool(value),'details':details})
soup=BeautifulSoup((HERE/'index.html').read_text(),'html.parser');missing=[]
for e in soup.select('[href], [src]'):
    u=urlsplit(e.get('href',e.get('src','')))
    if not u.scheme and u.path and not (HERE/unquote(u.path)).exists():missing.append(u.path)
ck('All companion local links exist',not missing,missing)
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True)
    for width,height,name in [(1440,1050,'desktop'),(390,844,'mobile')]:
        page=b.new_page(viewport={'width':width,'height':height});page.context.set_offline(True);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((HERE/'index.html').as_uri());page.wait_for_load_state('load')
        state=page.evaluate('''() => ({overflow:document.documentElement.scrollWidth>innerWidth+2, images:[...document.images].filter(x=>!x.complete||x.naturalWidth===0).map(x=>x.src), headings:document.querySelectorAll('h2').length})''')
        ck(name+' offline rendering',not errors and not state['overflow'] and not state['images'],{'errors':errors,**state})
        page.screenshot(path=str(SUP/('reader-'+name+'.png')))
    b.close()
# Normalize layout whitespace; text completeness is distinct from absence of overlaps.
pdf=HERE/'render/New Siheon and Matteo Slides.pdf'
raw=subprocess.check_output(['pdftotext','-raw',str(pdf),'-'],text=True).split('\f')
spec=json.loads((SUP/'slides.json').read_text())
def norm(s):return re.sub(r'\s+','',s).replace('ﬁ','fi').replace('ﬂ','fl')
for i,d in enumerate(spec['slides']):
    body=norm(raw[i]);absent=[x for x in [d['title'],*d['visible']] if norm(x) not in body]
    ck(d['id']+' full visible copy exported',not absent,absent)
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'details':checks}
(SUP/'browser-verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if result['status']!='PASS':raise SystemExit(1)
