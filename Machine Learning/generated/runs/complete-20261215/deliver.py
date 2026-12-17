from book import *
from html import escape
from module_knowledge.build import _compact
import math,statistics

def verify_prior():
 for s in ['', '_FULL']:
  for p in earlier(s)[:2]:
   def content(f):
    with fitz.open(f.with_suffix('.pdf')) as d:return ''.join(''.join(page.get_text().splitlines()[2:-1]) for page in d)
   assert content(p)==content(old/p.name)

def audit(folder):
 files=[];records=[];pdfs=[]
 report=json.loads((folder/'build-report.json').read_text());assert report['status']=='checks-passed'
 verify_prior()
 for a in report['artifacts']:
  tex=Path(a['tex']);pdf=Path(a['pdf']);assert digest(pdf)==a['sha256'];files.append(tex);pdfs.append(pdf)
  doc=fitz.open(pdf);toc=doc.get_toc();sections=[(t,i) for n,t,i in toc if n==1];print(pdf.name,len(doc),len(toc),len(sections));assert all(0<i<=len(doc) for _,_,i in toc)
  assert len(sections)==12+len(info),sections
  assert sorted(a['cited'])==sorted(inventory)
  assert all(digest(snap/k)==sha for k,sha in inventory.items())
  links=[link.get('page') for page in doc for link in page.get_links() if link['kind'] in [1,4] and 'page' in link];assert all(0<=i<len(doc) for i in links);assert all(i-1 in links for _,i in sections)
  assert all(len(page.get_text().strip())>36 or page.get_images() for page in doc)
  s=tex.read_text();assert '/home/' not in s
  data=json.loads(tex.with_suffix('.evidence.json').read_text());assert len(data['components'])==7+len(info)
  for c in data['components']:
   src=Path(c['path']);assert digest(src)==c['sha256'];assert all(x in s for x in re.findall(r'\\begin\{Verbatim\}.*?\\end\{Verbatim\}',src.read_text(),re.S))
  records.append(dict(name=pdf.name,pages=len(doc),links=len(links),bookmarks=len(toc),sections=sections,anchor_pages=a['anchor_pages'],sha256=digest(pdf)));doc.close()
 assert [t for t,i in records[0]['sections']]==[t for t,i in records[1]['sections']]
 figs=sorted((folder/'figures').iterdir());pack=folder/(name+'_LaTeX.zip');
 with zipfile.ZipFile(pack,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for f in files+figs:z.write(f,f.relative_to(folder))
 extracted=folder/'extract';extracted.mkdir()
 with zipfile.ZipFile(pack) as z:z.extractall(extracted)
 with ThreadPoolExecutor(max_workers=2) as pool:
  for pdf,result in zip(pdfs,pool.map(compile_pdf,[extracted/f.name for f in files])):
   assert result['status']=='ok',result['log'][-500:]
   with fitz.open(pdf) as x,fitz.open(result['pdf']) as y:
    assert len(x)==len(y);diff=[]
    for i in range(len(x)):
     assert x[i].get_text()==y[i].get_text(),i
     if x[i].get_pixmap(colorspace=fitz.csGRAY).digest!=y[i].get_pixmap(colorspace=fitz.csGRAY).digest:diff.append(i+1)
    assert not diff,diff[:10];print('Archive extract verified',pdf.name,len(x))
 dump(folder/'verification.json',{'editions':records,'frozen_sources':len(inventory),'prior_feedback_body_text':'matches after folios and running heads removed','figures':len(figs),'archive_rebuild':'all pages same text and greyscale raster at 72 dpi','mock_keys':'no separate final keys supplied','review_required':True})
 html='''<!doctype html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Machine Learning · Study notes</title><style>body{font:18px/1.6 system-ui;margin:3em auto;max-width:56rem;padding:0 1em;color:#1c3844;background:#fffefa}a{color:#006255;text-underline-offset:.18em}li{padding:.6em .2em;border-bottom:1px solid #dae6e6}h1{line-height:1.15}small{color:#44656c}</style><small>EFDS · AUTUMN 2026</small><h1>Machine Learning</h1>'''
 html+=' · '.join(f'<a href="{r["name"]}">{label} ({r["pages"]} pages)</a>' for r,label in zip(records,['Study book','Cited edition']))+f' · <a href="{pack.name}">Editable LaTeX</a><p>Use the study book for revision. The cited edition adds source references and review notes. Final mock answers are independent workings, not an official key.</p><ol>'
 for (title,i),(_,j) in zip(records[0]['sections'],records[1]['sections']):html+=f'<li><a href="{pdfs[0].name}#page={i}">{escape(title)}</a> · <small>p. {i} / <a href="{pdfs[1].name}#page={j}">cited p. {j}</a></small></li>'
 (folder/'index.html').write_text(html+'</ol></html>')

def publish(folder):
 records=json.loads((folder/'verification.json').read_text())['editions'];paths=[folder/r['name'] for r in records]+[folder/(name+'_LaTeX.zip'),folder/'index.html'];assert all(not (gen/p.name).exists() for p in paths)
 for p in paths:shutil.copy2(p,gen/p.name);assert digest(p)==digest(gen/p.name);print(gen/p.name)
if __name__=='__main__':(publish if len(sys.argv)>2 and sys.argv[2]=='publish' else audit)(base/sys.argv[1])
