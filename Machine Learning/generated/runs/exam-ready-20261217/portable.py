import sys,json,os,pymupdf,hashlib
from pathlib import Path
from module_knowledge.build import compile_pdf
from concurrent.futures import ThreadPoolExecutor
os.environ['NOTES_OFFLINE']='1'
base=Path.cwd();cfg=json.loads((base/'revision.json').read_bytes());stem=cfg['stem'];paths=[base/'rebuild'/(stem+s+'.tex')for s in ('','_FULL')]
with ThreadPoolExecutor(2) as workers:rs=list(workers.map(compile_pdf,paths))
for rec in rs:
    assert rec['status']=='ok',rec['log'][-320:]
    path=Path(rec['pdf']);other=base/'release'/path.name
    with pymupdf.open(path)as a,pymupdf.open(other)as b:
        assert len(a)==len(b) and a.get_toc()==b.get_toc()
        assert all(x.get_text()==y.get_text() and len(x.get_links())==len(y.get_links())for x,y in zip(a,b));print('Archive rebuild matched:',len(a),'pages',len(a.get_toc()),'headings');rec['pages_matched']=len(a)
(base/'portable-check.json').write_text(json.dumps(rs,indent=2))