from pathlib import Path
import nbformat as nb, json,hashlib,zipfile,re
from bs4 import BeautifulSoup
base=Path(__file__).parent;dest=base/'Machine_Learning_Python.ipynb';module=base.parents[2];src=module/'source'
assert dest.exists(), 'Notebook not created'
n=nb.read(dest,4);nb.validate(n);book='\n'.join(c.source for c in n.cells);codes=[c for c in n.cells if c.cell_type=='code'];assert all(c.execution_count and not any(o.output_type=='error' for o in c.outputs) for c in codes)
assert len(codes)>25
for f in sorted([*src.glob('tutorials/2026*/*.py'),*src.glob('lectures/2026*/*.py'),*src.glob('miscellaneous/*.py')]):assert f.read_text().strip() in book,f
for f in src.glob('tutorials/2026*/*.ipynb'):
 for c in json.loads(f.read_text())['cells']:
  if c['cell_type']=='code':assert ''.join(c['source']).strip() in book
z=zipfile.ZipFile(next(src.glob('tutorials/*_08/cheatsheet.zip')));assert z.read('cheatsheet.py').decode().strip() in book
for x in ['def fun1','def fun2','def fun3','def ro(','def early_stopping','np.linalg.svd','def feedforward','torch','def js_vs_ols','def pretest_beta1','W1','Problem Set 8']:assert x in book,x
h=dest.with_suffix('.html');soup=BeautifulSoup(h.read_text(),'html.parser');inputs=soup.select('.jp-CodeCell .jp-InputArea pre');print('Inputs',len(inputs),len(codes));assert len(inputs)==len(codes)
for c,t in zip(codes,inputs):assert t.get_text().strip()==c.source.strip(),c.source[:50]
for c in codes:
 cell=soup.find(id='cell-id='+c.id)
 stdout=''.join(o.text for o in c.outputs if o.output_type=='stream')
 assert stdout.strip()==''.join(p.get_text() for p in cell.select('.jp-OutputArea-output pre')).strip(),c.id
 tables=[t.get_text(' ',strip=True) for t in cell.select('.jp-OutputArea-output table')]
 expected=[t.get_text(' ',strip=True) for o in c.outputs if 'text/html' in o.get('data',{}) for t in BeautifulSoup(o.data['text/html'],'html.parser').select('table')]
 assert tables==expected,c.id
print('Printed results and',len(soup.select('.jp-OutputArea-output table')),'output tables matched')
assert all(soup.find(id=a['href'][1:]) is not None for a in soup.select('a[href^="#"]') if a['href']!='#')
assert all(i.get('src','').startswith('data:') for i in soup.select('img'))
ledger=json.loads((base/'listings.json').read_text())
refs=soup.select('details pre')
assert len(refs)==len(ledger)==len(soup.select('summary'))
for row,pre in zip(ledger,refs):
 assert row['sha256']==hashlib.sha256(pre.get_text().strip().encode()).hexdigest(),row['listing']
 assert row['listing']==pre.find_parent('details').summary.get_text()
assert [c.execution_count for c in codes]==list(range(1,len(codes)+1))
assert not any(o.get('name')=='stderr' for c in codes for o in c.outputs)
from base64 import b64decode
assert [b64decode(i['src'].split(',',1)[1]) for i in soup.select('img')]==[b64decode(o.data['image/png']) for c in codes for o in c.outputs if 'image/png' in o.get('data',{})]
originals=[*src.glob('tutorials/2026*/*.py'),*src.glob('lectures/2026*/*.py'),*src.glob('miscellaneous/*.py')]
orig_cells=[c for f in src.glob('tutorials/2026*/*.ipynb') for c in json.loads(f.read_text())['cells'] if c['cell_type']=='code' and ''.join(c['source']).strip()]
with zipfile.ZipFile(next(src.glob('tutorials/*_08/weights.zip'))) as weights:
 for j in range(1,6):assert weights.read(f'layer{j}.csv').decode().replace('\r','').strip() in book
print(len(originals),'loose scripts, one archived script,',len(orig_cells),'nonempty notebook inputs and five tables matched')
for marker in ['PS5 · shape and noise','PS5 · polynomial fit','Tutorial 8 · line by line','One update, two batches','corrected_coverage','ridge_path','compare_neighbours']:
 assert marker in book,marker
assert all(soup.find(id='w'+str(j)) for j in range(1,13))
final_results=''.join(o.text for o in codes[-1].outputs if o.get('name')=='stdout')
assert '0.952' in final_results and '0.797' in final_results
print('Cells',len(n.cells),'figures',len(soup.select('img')),'references',len(soup.select('details')),'bytes',dest.stat().st_size,h.stat().st_size)
print([(i,c.outputs[0].get('text','')[:100]) for i,c in enumerate(codes) if c.outputs and c.outputs[0].get('name')=='stderr'])
