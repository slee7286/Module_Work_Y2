"""Install verified additions only, replacing the navigation page last."""
from pathlib import Path
from tempfile import TemporaryDirectory
from test_model import stem,root,sha,xl,check,case
import os,json,shutil,re,pymupdf as f,sys
from urllib.parse import urlsplit
folder=root/'delivery';g=root.parents[1];base=root.parent/'contents-20261216'/'book02'
load=lambda p:json.loads(p.read_text())
accepted=load(root/'accepted.json');staged=load(root/'staged.json');browser=load(folder/'browser.json');prior=load(base/'published.json')
assert browser['index_sha256']==staged['index.html'] and not browser['external_requests']
assert staged[stem+'.xlsx']==accepted['workbook'] and accepted['scores']==[12,12]
assert len(accepted['editions'])==2 and all(staged[q['file']]==q['sha256'] for q in accepted['editions'])
assert set(staged)=={stem+s for s in ('.pdf','_FULL.pdf','.xlsx')}|{'index.html'}
assert all(sha(folder/k)==v for k,v in staged.items())
assert sha(base/'index.html')==prior['index_sha256'] and all(sha(g/k)==v for k,v in prior['sha256'].items())
assert all(sha(root.parents[2]/x['path'])==sha(root/'snapshot'/x['path'])==x['sha256'] for x in case['sources'].values())
if '--install' in sys.argv:
    assert sha(g/'index.html')==prior['index_sha256']
    with TemporaryDirectory(dir=g,prefix='.dv-stage-') as tmp:
        for k in staged:
            assert k=='index.html' or not os.path.lexists(g/k)
            shutil.copyfile(folder/k,Path(tmp)/k);assert sha(Path(tmp)/k)==staged[k]
        for k in sorted(staged,key=lambda name:name=='index.html'):
            if k=='index.html':assert sha(g/k)==prior['index_sha256']
            os.replace(Path(tmp)/k,g/k)
assert all(sha(g/k)==v for k,v in {**staged,**prior['sha256']}.items())
book=g/(stem+'.xlsx');check(xl.load_workbook(book,data_only=True));wb=xl.load_workbook(book);assert sum(c.data_type=='f' for t in wb for row in t for c in row)==accepted['formulas']
for r in accepted['editions']:
    with f.open(g/r['file']) as d:assert len(d)==r['pages'] and len(d[1].get_links())==r['contents_links'] and 'DV Press' in d[0].get_text()
pagecounts={}
for k in [*prior['sha256'],*staged]:
    if k.endswith('.pdf'):
        with f.open(g/k) as doc:pagecounts[k]=len(doc)
links=re.findall(r'<a href="([^"]+)"',(g/'index.html').read_text());assert len(links)==browser['links']==prior['links']+3
for ref in links:
    u=urlsplit(ref);assert not u.scheme and (g/u.path).is_file() and u.path in {*prior['sha256'],*staged,'Corporate-Finance-and-Capital-Markets_MASTER.pdf','Corporate-Finance-and-Capital-Markets_MASTER_FULL.pdf'}
    if u.fragment:assert u.fragment.startswith('page=') and 1<=int(u.fragment[5:])<=pagecounts[u.path]
receipt=dict(directory=str(g),added=staged,previous_index=str(base/'index.html'),main_editions_unchanged=list(prior['sha256']),sources_unchanged=len(case['sources']),page_counts=pagecounts,links=len(links),model_tests=load(root/'pilot01'/'model-checks.json')['cases'],practice=accepted['scores'])
if '--install' in sys.argv:(root/'published.json').write_text(json.dumps(receipt,indent=2))
else:assert load(root/'published.json')==receipt
print('Published files verified:', g, list(staged),pagecounts,len(links),'links',accepted['scores'],'practice scores; course files and both main books and ZIP unchanged.')
