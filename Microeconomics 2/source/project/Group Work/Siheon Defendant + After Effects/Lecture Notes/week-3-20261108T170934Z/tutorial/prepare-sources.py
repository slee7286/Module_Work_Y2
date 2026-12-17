from pathlib import Path
import re,json,hashlib
import pymupdf as fitz
T=Path(__file__).resolve().parent; R=T.parent
W1=R.parent/'week-1-20261108T160556Z'
W2=R.parent/'week-2-20261108T163340Z'
S=R/'snapshot/source/tutorials/2026-10-22_03'

def esc(s):
    return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}.get(c,c) for c in s)
def prose(s):
    s=re.sub(r'(\w)-\s*\n(\w)',r'\1\2',s)
    s=re.sub(r'(?m)^\(([a-f])\)',lambda m:'ZZSUBPART'+m[1]+'ZZ',s)
    s=re.sub(r'\s+',' ',s).strip()
    s=esc(s)
    for a,b in [('ˆδ',r'$\hat\delta$'),('δ',r'$\delta$'),('σ',r'$\sigma$'),('−d',r'$-d$')]:
        if a=='δ': s=re.sub(r'(?<!hat)δ',lambda _:b,s)
        else: s=s.replace(a,b)
    s=s.replace('$\\hat$\\delta$$',r'$\hat\delta$')
    s=re.sub(r'ZZSUBPART([a-f])ZZ',lambda m:'\n\n'+r'\textbf{('+m[1]+')} ',s)
    return s
# Original questions are copied from the prior frozen PDF, not authored notes.
p=W1/'snapshot/source/tutorials/2026-10-08_01/PS 1.pdf'
d=fitz.open(p);q='\n'.join('\n'.join(pg.get_text().splitlines()[0:-1])for pg in d)
q=q[q.index('1. Suppose'):]
parts=re.split(r'(?m)^(?=[1-4]\. )',q)
for part in parts:
 if not part.strip():continue
 n=part[0];(T/f'question-PS1-Q{n}.tex').write_text(prose(part)+'\n')
# PS2 includes seven complete question blocks, two continued across pages.
d=fitz.open(S/'PS2-1.pdf');lines=[]
for pg in d:
 ls=pg.get_text().splitlines();lines+=ls[:-1]
s='\n'.join(lines);s=s[s.index('1. For each'):]
s=s.replace('\n2\nGame Theory\n','\nGAMESECTION\n')
a,b=s.split('GAMESECTION')
for group,txt in [('DE',a),('GT',b)]:
 for part in re.split(r'(?m)^(?=[1-4]\. )',txt):
  if not part.strip():continue
  n=part.strip()[0];out=prose(part)
  # Full formula objects, not extracted superscript-loss strings.
  out=out.replace('y = S(p) = sp$\\sigma$,',r'\[y=S(p)=sp^{\sigma},\]')
  out=out.replace('log(y) = log(s) + $\\sigma$ log(p).',r'\[\log(y)=\log(s)+\sigma\log(p).\]')
  (T/f'question-PS2-{group}-Q{n}.tex').write_text(out+'\n')
# Preserve original schematic vectors, with every text label removed and re-typeset natively.
F=T/'figures';F.mkdir(exist_ok=True)
D=fitz.open(S/'Tutorial 3 slides.pdf');figs=[]
configs=[(9,(234,43,449,220),[(403,210,'Quantity $y$'),(239,52,'Price $p$'),(295,103,'$P_D(y)$'),(244,138,'$\\hat p$')]),(14,(78,29,379,242),[(176,225,'$y^m$'),(288,225,'$\\hat y$'),(100,148,"$c'(y)$"),(111,132,'$p^m$'),(336,165,'$P_D(y)$'),(355,142,'$MC$'),(212,95,"$T=CS(c'(y))$"),(231,238,'Rides $y$'),(82,39,'Price $p$')])]
for n,box,labels in configs:
 doc=fitz.open();doc.insert_pdf(D,from_page=n-1,to_page=n-1);pg=doc[0]
 for b in pg.get_text('dict')['blocks']:
  for l in b.get('lines',[]):
   for s in l['spans']:
    bb=fitz.Rect(s['bbox'])
    if bb.intersects(fitz.Rect(box)):pg.add_redact_annot(bb,fill=False)
 pg.apply_redactions(images=0,graphics=0,text=0);pg.set_cropbox(fitz.Rect(box));pdf=F/f'p{n:03}-art.pdf';doc.save(pdf)
 x0,y0,x1,y1=box;w=x1-x0;h=y1-y0
 tex=[r'\begingroup\setlength{\unitlength}{1bp}',r'\resizebox{.85\linewidth}{!}{\begin{picture}('+str(w)+','+str(h)+')',r'\put(0,0){\includegraphics{tutorial/figures/p'+f'{n:03}'+r'-art.pdf}}']
 for x,y,label in labels:tex.append(r'\put('+f'{x-x0:.3f},{y1-y:.3f}'+r'){\makebox(0,0)[lb]{{\fontspec{Nimbus Sans}\fontsize{9}{10.5}\selectfont '+label+r'}}}')
 tex += [r'\end{picture}}\endgroup'];(F/f'p{n:03}.tex').write_text('\n'.join(tex)+'\n')
 figs.append({'id':f'T3-F{n}','source':'source/tutorials/2026-10-22_03/Tutorial 3 slides.pdf','physical_page':n,'crop_bp':box,'asset':str(pdf.relative_to(R)),'labels':'all native LaTeX; original vector artwork retained, source text redacted','sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'placement':'before dependent explanation','review':'source inspected'})
(T/'figure-provenance.json').write_text(json.dumps(figs,indent=2))
# Read-only dependency declaration, including earlier stable-ID records.
deps=[p,W1/'tutorial/question-ledger.json',W1/'tutorial/practice-pairing.json',W1/'tutorial/body.tex',W2/'tutorial/practice-pairing.json',W2/'tutorial/assembly-ledger.json']+list(S.glob('*.pdf'))
(T/'dependencies.json').write_text(json.dumps([{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'role':'prior frozen PS1 original question dependency' if p.name=='PS 1.pdf' else 'read-only source or continuity ledger'}for p in deps],indent=2))
print('Prepared',len(list(T.glob('question-PS*.tex'))),'question files,',len(figs),'genuine vector figures')
