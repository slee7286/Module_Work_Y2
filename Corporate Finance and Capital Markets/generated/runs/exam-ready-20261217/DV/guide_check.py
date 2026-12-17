from pathlib import Path
import json,sys,zipfile,hashlib,os,openpyxl,pymupdf
from module_knowledge.build import compile_pdf
here=Path(__file__).resolve().parent; old=here.parents[2];name='DV_Press_Section_13';src=old/(name+'.xlsx');dest=here/src.name
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=json.loads((old/'runs/dv-press-pilot-20261217/accepted.json').read_text());assert audit['workbook']==sha(src)
before=b'PDF page 72 (study) or 91 (cited)';after=b'PDF page 73 (study) or 92 (cited)'
# Preserve formulas, cell styling, notes, navigation and precomputed results, byte-for-byte except Start text.
with zipfile.ZipFile(src)as a,zipfile.ZipFile(dest,'x')as b:
    for z in a.infolist():b.writestr(z,a.read(z).replace(before,after))
with zipfile.ZipFile(src)as a,zipfile.ZipFile(dest)as b:
    assert b.testzip()is None and a.namelist()==b.namelist()
    assert [s for s in a.namelist()if a.read(s)!=b.read(s)]==['xl/worksheets/sheet1.xml']
    assert b.read('xl/worksheets/sheet1.xml').replace(after,before)==a.read('xl/worksheets/sheet1.xml')
w=openpyxl.load_workbook(dest);cache=openpyxl.load_workbook(dest,data_only=True);assert w.sheetnames==audit['tabs']
formulas=[(s.title,c.coordinate)for s in w for row in s for c in row if c.data_type=='f'];assert len(formulas)==audit['formulas']
assert all(cache[t][a].value is not None and cache[t][a].data_type!='e'for t,a in formulas)
results={'formulas':len(formulas),'tabs':len(w.sheetnames),'original':sha(src),'new':sha(dest),'change':'Start: updated Section 13 physical page references only.'}
os.environ['NOTES_OFFLINE']='1'
for suf in ['','_FULL']:
    p=here/(name+suf+'.tex');q=p.with_suffix('.pdf');r=compile_pdf(p);assert r['status']=='ok',r['log'][-340:]
    with pymupdf.open(q)as doc,pymupdf.open(old/q.name)as earlier:
        assert len(doc)==len(earlier)==7
        for x,y in zip(doc,earlier):
            assert ''.join(x.get_text().split())==''.join(y.get_text().split()).replace('72–76','73–77').replace('91–96','92–97'),x.number
        results[q.name]=dict(pages=len(doc),old=sha(old/q.name),new=sha(q))
(here/'verified.json').write_text(json.dumps(results,indent=2));print('Updated and compared both guides and original workbook:',len(formulas),'cached formulas')