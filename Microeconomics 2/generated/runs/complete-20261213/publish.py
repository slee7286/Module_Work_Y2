"""Publish only the verified books and tested self-contained zip; retain every earlier edition."""
import html,os,re,sys,json,hashlib,zipfile
from pathlib import Path as P
import pymupdf as f
from assemble import r,name,load,dump
out=r/sys.argv[1];g=r.parents[1];v=load(out/'verification.json');z=load(out/'bundle-checks.json');assert v['complete'] and not v['issues'] and v['available_paths']==v['cited_paths']==58
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); records={}
for label,doc in v['editions'].items():
    file=label+'.pdf';assert z['rebuild'][file]['toc_text_and_renders_identical'];assert sha(out/file)==doc['sha256'];assert len(f.open(out/file))==doc['pages'];records[file]=doc['sha256']
file=name+'_LaTeX.zip';assert sha(out/file)==z['sha256'];records[file]=z['sha256'];clean=v['editions'][name];full=v['editions'][name+'_FULL'];assert all(not (g/file).exists() for file in [*records,'index.html'])
chapters=clean['chapter_map'];keys=list(chapters);assert len(keys)==22 and keys==list(full['chapter_map'])
assert (g/'runs/mega-weeks-1-5-20261108T183353Z/Microeconomics_2_Weeks_1-5.pdf').is_file()
index='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Microeconomics 2 • 2026–27</title><style>body{max-width:48rem;margin:7vh auto;padding:0 1.25rem 3rem;font:17px/1.55 system-ui;color:#183b50}h1{font:700 2.6rem Georgia,serif;margin:0}a{color:#076b61;text-underline-offset:.18em}li{margin:.55rem 0}summary{cursor:pointer}b{color:#087568}</style><body><b>BUSI50001 · 2026–27</b><h1>Microeconomics 2</h1>'''
index+=f'<p><strong><a href="{name}.pdf">Complete study notes</a></strong> · {clean["pages"]} pages</p><p><a href="{name}_FULL.pdf">Cited edition</a> · {full["pages"]} pages &nbsp; / &nbsp; <a href="{name}_LaTeX.zip">Editable LaTeX and figures</a></p><h2>Jump to a chapter</h2><ul>'
for k in keys:
    p,q,t=chapters[k];fpage=full['chapter_map'][k][0]
    index+=f'<li><a href="{name}.pdf#page={p}">{html.escape(t)}</a> · PDF p. {p} · <a href="{name}_FULL.pdf#page={fpage}">cited</a></li>'
index+=f'</ul><details><summary>Earlier edition</summary><p><a href="runs/mega-weeks-1-5-20261108T183353Z/Microeconomics_2_Weeks_1-5.pdf">Weeks 1–5</a></p></details></body></html>'
for file,h in records.items():
    with (g/file).open('xb') as fp:fp.write((out/file).read_bytes())
    assert sha(g/file)==h
with (g/'index.html').open('x') as fp:fp.write(index)
links=re.findall(r'href="([^"]+)"',(g/'index.html').read_text());assert links
for link in links:
    fn,_,pg=link.partition('#page=');assert (g/fn).is_file()
    if pg:assert 1<=int(pg)<=len(f.open(g/fn))
assert zipfile.ZipFile(g/(name+'_LaTeX.zip')).testzip() is None
print(g,len(links),'valid links');print([(fn,(g/fn).stat().st_size) for fn in records]);dump(out/'publication.json',{'files':records,'links':links,'folder':str(g)})
