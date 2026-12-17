"""Fail if a reference was lost; never run student or lecturer source files."""
import base64, hashlib, json, os, re, sys, zipfile
from pathlib import Path
import nbformat
from bs4 import BeautifulSoup

here = Path(__file__).resolve().parent
root = here.parents[2]
src = root / 'source'
stem = 'Machine_Learning_Python'
master = here / 'book01'
def sha(data): return hashlib.sha256(data).hexdigest()
def panels(path):
    text = path.read_text()
    pat = r'\\begin\{(Verbatim|verbatim|lstlisting)\}(?:\[.*?\])?\n(.*?)\\end\{\1\}'
    return [(text[:m.start()].count('\n')+1, m.group(2).strip()) for m in re.finditer(pat, text, re.S)]

def check(directory):
    dest = directory / (stem+'.ipynb')
    n = nbformat.read(dest, 4)
    nbformat.validate(n)
    doc = BeautifulSoup(dest.with_suffix('.html').read_text(),'html.parser')
    codes = [c for c in n.cells if c.cell_type=='code']
    # Match actual code and reference listings, not text in an explanatory paragraph.
    display = [c.source if c.cell_type=='code' else '\n'.join(re.findall(r'```[^\n]*\n(.*?)\n```',c.source,re.S)) for c in n.cells]
    reports: dict[str,dict] = {}; gaps = []
    for suffix in ['', '_FULL']:
        path = master / ('Machine_Learning_Complete'+suffix+'.tex')
        entries = panels(path)
        assert len(entries)==214, len(entries)
        rows = []
        for i,(line,source) in enumerate(entries,1):
            # The only typesetting change retained is the transpose in the SVD plot title.
            actual = source.replace('After applying V^T (rotation)', 'After applying Vᵀ (rotation)') if i==205 else source
            ids=[j+1 for j,t in enumerate(display) if actual in t]
            if not ids: gaps.append(i)
            rows.append(dict(number=i,line=line,cells=ids,transposition_glyph_changed=actual!=source,sha256=sha(source.encode())))
        reports[path.name] = dict(blocks=rows, distinct=len(set(s for _,s in entries)), sha256=sha(path.read_bytes()))
    assert not gaps, f'Missing code or printed outputs: {sorted(set(gaps))}'
    print('Code and output panels matched:', [(k,len(v['blocks']),v['distinct']) for k,v in reports.items()])
    ledger=[]
    def locate(name,raw):
        key=raw.decode('utf-8').replace('\r\n','\n').strip()
        ids=[j+1 for j,t in enumerate(display) if key in t]
        assert key and ids, name
        ledger.append(dict(name=name,sha256=sha(raw),cells=ids))
    for current,dirs,files in os.walk(src):
        dirs[:]=[d for d in dirs if d.casefold() not in {'project','projects','.ipynb_checkpoints'}]
        for fn in sorted(files):
            path=Path(current)/fn; name=str(path.relative_to(src))
            if path.suffix=='.py': locate(name,path.read_bytes())
            elif path.suffix=='.ipynb':
                for j,c in enumerate(json.loads(path.read_text())['cells'],1):
                    text=''.join(c['source'])
                    if c['cell_type']=='code' and text.strip(): locate(name+f' cell {j}',text.encode())
            elif path.suffix=='.zip':
                with zipfile.ZipFile(path) as z:
                    for file in z.namelist():
                        if any(p.casefold() in {'project','projects'} for p in Path(file).parts[:-1]):continue
                        if file.endswith(('.py','.csv','requirements.txt')):locate(name+' / '+file,z.read(file))
            elif path.suffix=='.png':
                png = path.read_bytes(); encoded = base64.b64encode(png).decode()
                ids=[j+1 for j,t in enumerate(display) if encoded in t.replace('\n','')]
                assert ids, 'Full photograph missing'
                ledger.append(dict(name=name,sha256=sha(png),cells=ids))
    assert len(ledger)==31, len(ledger)
    inline = ('def compute_average(', 'def count_above_average(', 'def linear_search(',
              'def binary_search(', 'def my_max(', 'def count_frequencies(',
              'np.unravel_index(', 'np.cov(', 'np.min(np.norm(Y - X@β))',
              'np.mean(Y[mask])', 'def polynomial_regression_matrix(', 'IndexError')
    absent=[key for key in inline if not any(key in s for s in display)]
    assert not absent, f'Missing inline exercises and poll choices: {absent}'
    assert any('def extended_chatbot():' in s and 'they make up everything!' in s for s in display)
    assert all(any(marker in s for s in display) for marker in ('KFoldXV', 'Best parameters', 'softmax output', 'lowest validation loss', 'np.corrcoef', 'np.random.choice([0, 1], size=n)'))
    assert all(len(c.source)>0 for c in n.cells)
    assert len(codes)==75 and [c.execution_count for c in codes]==list(range(1,len(codes)+1))
    assert all(o.output_type!='error' and o.get('name')!='stderr' for c in codes for o in c.outputs)
    assert len(doc.select('img'))==17 and all(i.get('alt') and 'No description' not in i.get('alt') for i in doc.select('img'))
    assert not any(t.get('src') for t in doc.select('script'))
    assert not any(t.get('href','').startswith('http') for t in doc.select('link'))
    out='\n'.join(o.text for c in codes for o in c.outputs if o.get('name')=='stdout')
    for marker in ['Boundary update: 142', 'PCA storage: 5305', '0.0121', '73 updates', 'Full image:', 'Rank 200', 'PS5 original settings', 'Shape check:', '0.952', '0.797']:
        assert marker in out,marker
    for c in n.cells:
        if '<details>' in c.source:
            assert len(c.source.split('</summary>')[1].split('```')[0].strip())>=35 or len(c.source.split('```\n')[-1].split('</details>')[0])>=35,c.id
    html=dest.with_suffix('.html')
    print('Source matches:',len(ledger),'| executable cells:',len(codes),'| native image descriptions:',len(doc.select('img')))
    return dict(sources=ledger,books=reports,notebook_sha256=sha(dest.read_bytes()),html_sha256=sha(html.read_bytes()),code_cells=len(codes),references=len(doc.select('details pre')),images=len(doc.select('img')))

if __name__=='__main__':
    report=check(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here)
    if len(sys.argv)==1: (here/'coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')