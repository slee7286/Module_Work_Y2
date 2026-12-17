"""Promote only the checked PDFs, editable bundle and index. Guard against intervening edits."""
from audit import here,generated,prior,read,stem,Path,sys,os,dump,digest,fitz
import re,shutil,zipfile
folder=here/sys.argv[1];pub=folder/'publication'
previous=read(prior/'published.json'); expected={**previous['sha256'],'index.html':previous['index_sha256']}
coverage=read(folder/'coverage.json');audit=read(folder/'verification.json');packed=read(folder/'portable.json');web=read(folder/'browser.json')
assert audit['full_scope'] and coverage['full_scope'] and coverage['indexed']==coverage['files']==108
assert coverage['figures']==packed['figures']==audit['figures']==98
assert web['index_sha256']==digest(folder/'index.html') and not web['external_requests']
files={k:pub/k if k!='index.html' else folder/k for k in expected}
for k,sha in expected.items():
    old=prior/k if k=='index.html' else prior/'publication'/k
    assert digest(old)==sha==digest(generated/k),('intervening change',k)
    assert not (generated/k).is_symlink() and not files[k].is_symlink()
for tag in ['','_FULL']:
    name=stem+tag; k=name+'.pdf';record=audit['editions'][tag or 'study'];aux=coverage['editions'][name]
    assert record['pdf']==digest(files[k])==aux['sha256'] and not aux['review']
    assert packed['verified'][k]==aux['pages']==record['pages']
    assert record['printed_entries']==200 and len(record['outline'])==477
assert packed['sha256']==digest(files[stem+'_LaTeX.zip'])
links=re.findall(r'href="([^"]+)"',files['index.html'].read_text());assert len(links)==web['links']
assert all(Path(v.split('#')[0]).name==v.split('#')[0] and (generated/v.split('#')[0]).is_file() for v in links)
assert all(not (generated/('.'+k+'.nav-revision')).exists() for k in files)
ready={}
for k,f in files.items():
    stage=generated/('.'+k+'.nav-revision');shutil.copyfile(f,stage);assert digest(stage)==digest(f);ready[k]=stage
for k,stage in ready.items():
    assert digest(generated/k)==expected[k];os.replace(stage,generated/k)
checks={k:digest(generated/k) for k in files};assert checks=={k:digest(f) for k,f in files.items()}
for tag in ['','_FULL']:
    doc=fitz.open(generated/(stem+tag+'.pdf'));assert doc.get_toc()==audit['editions'][tag or 'study']['outline']
with zipfile.ZipFile(generated/(stem+'_LaTeX.zip')) as z:assert z.testzip() is None and len(z.namelist())==packed['members']
assert re.findall(r'href="([^"]+)"',(generated/'index.html').read_text())==links
index_sha=checks.pop('index.html');dump(folder/'published.json',dict(directory=str(generated),sha256=checks,index_sha256=index_sha,links=len(links),previous=str(prior)))
print('Verified:',generated,list(files),len(links),'index links')
