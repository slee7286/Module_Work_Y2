#!/usr/bin/env python3
"""Final component artifact checks and physical-page review locators."""
from pathlib import Path
import json,re,hashlib,unicodedata
import pymupdf as fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;R=H.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
verification=json.loads((H/'verification-results.json').read_text())
assert verification['body_sha256']==sha(H/'body.tex')
sourcechecks=[]
for z in json.loads((R/'source-manifest.json').read_text()):
 if z['component']=='lecture':
  p=R/'snapshot'/z['path'];assert sha(p)==z['sha256'];sourcechecks.append({'source':z['path'],'hash_match':True})
out={};docs={}
for stem in ['audit-clean','audit-full']:
 d=fitz.open(H/(stem+'.pdf'));docs[stem]=d
 text='\n'.join(p.get_text() for p in d)
 (H/(stem+'.extracted.txt')).write_text(text)
 log=(H/(stem+'.log')).read_text()
 assert 'Overfull' not in log and 'Missing character' not in log and 'LaTeX Font Warning' not in log
 assert not any(p.get_images() for p in d)
 norm=unicodedata.normalize('NFKC',text)
 assert '28%' in norm and 'non-assessed' in norm.lower() and 'Contents' in norm
 assert 'W04-T' not in norm and '[unrendered' not in norm
 if stem=='audit-clean':
  assert 'auto-transcripts render' not in norm and 'source/lectures' not in norm
 else:assert 'auto-transcripts render' in norm and 'Slide 27 also prints' in norm
 out[stem]={'pages':len(d),'sha256':sha(H/(stem+'.pdf')),'overfull':0,'missing_glyphs':0,'font_warnings':0,'embedded_images':0,'selectable_text':True}
 for b in range(0,len(d),4):
  sheet=Image.new('RGB',(1200,1700),'white');dr=ImageDraw.Draw(sheet)
  for j in range(b,min(b+4,len(d))):
   pix=d[j].get_pixmap(matrix=fitz.Matrix(1,1));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((590,820));x=(j-b)%2*600;y=(j-b)//2*850;sheet.paste(im,(x,y+20));dr.text((x+10,y+3),f'{stem} physical page {j+1}',fill='black')
  sheet.save(H/f'{stem}-contact-{b//4+1}.png')
 for i,p in enumerate(d):
  if any(q in p.get_text() for q in ['Reading reaction diagrams','Cournot versus Bertrand: interpret','Question/scenario','What the reputation curve']):
   p.get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(H/f'{stem}-key-{i+1:03}.png')
locators={
 'W04-G-date':'provisional',
 'W04-G-textbook':'Slide 81 lists',
 'W04-G-case-law':'phase-one deadline',
 'W04-G-prior-regions':'Restriction: for',
 'W04-C1':'exact constant-elasticity best response',
 'W04-C2':'exact model predicts 28',
 'W04-C3':'there is no attained best response',
 'W04-C4':'Interior restriction',
 'W04-C5':'Out is not an action',
 'W04-C6':'first cafe requires',
}
locations=[]
for ident,needle in locators.items():
 row={'id':ident,'search_text':needle,'editions':{}}
 for stem,d in docs.items():
  pp=[]
  for i,p in enumerate(d):
   norm=' '.join(unicodedata.normalize('NFKC',p.get_text()).split())
   if needle.lower() in norm.lower():pp.append(i+1)
  row['editions'][stem+'.pdf']=pp
 locations.append(row)
(H/'review-locations.json').write_text(json.dumps(locations,indent=2)+'\n')
(H/'pdf-checks.json').write_text(json.dumps({'pdfs':out,'frozen_source_checks':sourcechecks,'verification_checks':verification['count'],'status':'passed'},indent=2)+'\n')
# Hash final outputs, not an earlier typography version.
deps=json.loads((H/'dependency-ledger.json').read_text())
deps['verification_dependencies']={'sympy':'1.14.0','mpmath':'1.3.0','local_target':'lecture/dependencies; loaded explicitly by verifier; repository environment unchanged'}
deps['outputs']=[{'path':'lecture/'+p.name,'sha256':sha(p)} for p in [H/'body.tex',H/'audit-clean.tex',H/'audit-full.tex',H/'audit-clean.pdf',H/'audit-full.pdf',H/'verification-results.json',H/'coverage-ledger.json',H/'figure-ledger.json',H/'assembly-ledger.json',H/'finish-audit.py']]
(H/'dependency-ledger.json').write_text(json.dumps(deps,indent=2)+'\n')
print(json.dumps({'status':'passed','pdfs':out,'verification_checks':verification['count'],'frozen_source_hashes':len(sourcechecks)},indent=2))
