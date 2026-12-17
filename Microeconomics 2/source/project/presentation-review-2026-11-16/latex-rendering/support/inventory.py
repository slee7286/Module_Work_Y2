"""Inventory authored HTML math without touching research captures or vendored pages."""
from pathlib import Path
from hashlib import sha256
import json,re
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[2];SUP=Path(__file__).resolve().parent;BACK=SUP/'before-html';BACK.mkdir(parents=True,exist_ok=True)
paths=[ROOT/'index.html']
for sub in ['main-handoff','math-expansion','formatting-update','outcome-update']:paths+=sorted((ROOT/sub).glob('*.html'))
mathlike=re.compile(r'[=<>≤≥∈∂∑Δαπγλδεκ]|\b(?:alpha|Delta|Lbar|pi_[a-z]|[pqwtGDS]_[a-zA-Z])\b|\d\s*[×−→]\s*\d')
rows=[];codes={};text={}
for p in paths:
    rel=p.relative_to(ROOT);dst=BACK/rel;dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():dst.write_bytes(p.read_bytes())
    soup=BeautifulSoup(p.read_text(),'html.parser');items=[]
    for el in soup.find_all(['code','p','li','td','th','h2','h3','pre']):
        if el.find_parent(class_='katex') or 'katex' in el.get('class',[]):continue
        value=el.get_text(' ',strip=True)
        if not value or not mathlike.search(value):continue
        if el.name=='code':codes.setdefault(value,[]).append(str(rel))
        elif el.name!='pre' and len(value)<900:text.setdefault(value,[]).append(str(rel))
        items.append({'tag':el.name,'text':value})
    rows.append({'path':str(rel),'sha256':sha256(p.read_bytes()).hexdigest(),'existing_katex':len(soup.select('.katex')),'math_candidates':len(items)})
inputs=[]
for base,glob in [(ROOT,'*.pptx'),(ROOT,'*.pdf'),(ROOT.parent/'Group Work','*.pptx')]:
    files=base.rglob(glob) if base==ROOT else base.glob(glob)
    for f in files:inputs.append({'path':str(f),'sha256':sha256(f.read_bytes()).hexdigest()})
result={'authored_pages':len(rows),'pages':rows,'protected_artifacts':inputs,'excluded':'Raw outcome-update/captures and vendored KaTeX demonstration pages are not authored reader pages.'}
result['protected_markdown']=[{'path':str(f),'sha256':sha256(f.read_bytes()).hexdigest()} for f in ROOT.rglob('*.md') if 'node_modules' not in f.parts and 'latex-rendering' not in f.relative_to(ROOT).parts]
result['protected_standalone_html']=[{'path':str(f),'sha256':sha256(f.read_bytes()).hexdigest()} for f in [ROOT/'siheon-concepts.html'] if f.is_file()]
result['protected_source_html']=[{'path':str(f),'sha256':sha256(f.read_bytes()).hexdigest()} for f in (ROOT/'outcome-update/captures').glob('*.html')]
(SUP/'inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
(SUP/'formula-candidates.json').write_text(json.dumps({'inline_code':[{'source':k,'pages':sorted(set(v))} for k,v in codes.items()],'text_nodes':[{'source':k,'pages':sorted(set(v))} for k,v in text.items()]},indent=2,ensure_ascii=False))
print(json.dumps({'authored_pages':len(rows),'code_candidates':len(codes),'text_candidates':len(text),'protected_decks_pdfs':len(inputs),'per_page':rows},indent=2))
