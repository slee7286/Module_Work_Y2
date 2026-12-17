"""Expose the verified local books. Keep the previous master names and runs untouched."""
from assemble import name,load,save,r,P,os,sys,sha,re
from html import escape
import shutil,zipfile,hashlib,pymupdf as f
out=r/sys.argv[1]; pub=out/'publication';target=r.parents[1]; v=load(out/'verification.json'); z=load(out/'portable.json');assert v['full_scope'] and v['indexed']==v['files']==108 and len(z['verified'])==2
ed=v['editions'];c=ed[name];cit=ed[name+'_FULL'];assert len(c['top'])==len(cit['top'])==34;fn1=name+'.pdf';fn2=name+'_FULL.pdf';fn3=name+'_LaTeX.zip'
products={fn1:c['sha256'],fn2:cit['sha256'],fn3:z['sha256']}
for filename,h in products.items():
 assert sha(pub/filename)==h
 if filename.endswith('.pdf'):
  assert len(f.open(pub/filename))==z['verified'][filename];assert ed[P(filename).stem]['review']==[]
assert len(c['practice'])==14
assert (out/'review-and-coverage.md').exists()
html='''<!doctype html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Corporate Finance and Capital Markets · 2026–27</title>
<style>body{font:17px/1.55 system-ui;margin:3rem auto;max-width:54rem;padding:0 1.3rem;color:#153249}p{max-width:48rem}a{color:#006965;text-underline-offset:.18em}nav{display:flex;flex-wrap:wrap;gap:.8rem 1.5rem;margin:1rem 0 2rem}nav a{padding:.7rem .9rem;border:1px solid #006965;border-radius:.35rem}nav a:first-child{background:#006965;color:white}h1{line-height:1.1;font-size:2.25rem}h2{font-size:1.1rem;color:#006965;margin-top:1.8em}ol{list-style:none;padding:0}li{display:flex;gap:1em;justify-content:space-between;border-top:1px solid #cfdcdb;padding:.55em 0}li span{font-variant-numeric:tabular-nums;white-space:nowrap;color:#445366;font-size:90%}summary{cursor:pointer}footer{border-top:1px solid #ceddde;margin-top:2em;padding-top:1em;font-size:.9em}</style><body><header>BUSI50004 · 2026–27</header><h1>Corporate Finance and Capital Markets</h1>'''
html+=f'<nav><a href="{fn1}">Study book · {c["pages"]} pages</a><a href="{fn2}">Cited edition · {cit["pages"]} pages</a><a href="{fn3}">Editable LaTeX</a></nav><p>Choose a topic to open the study book at that page. Numbers here count from the cover. Inside the book, the printed page numbers start after the contents.</p>'
for group,keys in [('Theory and applications',['intro']+[f'l{i:02}' for i in range(1,15)]),('Tutorials and problem sets',[f't{i:02}' for i in range(1,10)]+['ps09']),('Calculator, formulas and exam practice',['calc','guide','ex1','ex2','ex3','ex4','review']),('Further reading',['readA','readB'])]:
 html+='<h2>'+group+'</h2><ol>'
 for key in keys:
  d=c['top'][key];pg=d['physical'];title=escape(d['title']);html+=f'<li><a href="{fn1}#page={pg}">{title}</a><span>p. {pg}</span></li>'
 html+='</ol>'
html+='<details><summary>Earlier editions</summary><ul>'
for old in ['Corporate-Finance-and-Capital-Markets_MASTER.pdf','Corporate-Finance-and-Capital-Markets_MASTER_FULL.pdf']:
 if (target/old).is_file():html+=f'<li><a href="{old}">{"Cited" if "_FULL" in old else "Study"} edition · earlier partial notes</a></li>'
html+='</ul></details><footer>Private study copy. Worked solutions distinguish supplied answers from independent checks.</footer></body></html>'
(out/'index.html').write_text(html);assert not (target/'index.html').exists()
for fn in products:assert not (target/fn).exists(),fn
for fn,h in products.items():
 with (target/fn).open('xb') as dst,(pub/fn).open('rb') as src:shutil.copyfileobj(src,dst)
 assert sha(target/fn)==h
with (target/'index.html').open('x') as g:g.write(html)
actual=(target/'index.html').read_text();links=re.findall(r'href="([^"]+)"',actual);assert actual==html
for a in links:
 fn,sep,no=a.partition('#page=');assert (target/fn).is_file() and (target/fn).stat().st_size>0
 if sep:assert int(no) in {u['physical'] for u in c['top'].values()}
assert len([u for u in links if '#page=' in u])==len(c['top']);assert len(set(links))==len(links)
with zipfile.ZipFile(target/fn3) as zz:assert zz.testzip() is None and len(zz.namelist())==z['members']
save(out/'published.json',{'directory':str(target),'sha256':products,'links':len(links),'index_sha256':sha(target/'index.html')});print(target,[(s,(target/s).stat().st_size) for s in products],len(links),'links verified')
