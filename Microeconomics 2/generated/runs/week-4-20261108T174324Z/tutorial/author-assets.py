from pathlib import Path
import hashlib,json,shutil
import pymupdf as fitz
T=Path(__file__).resolve().parent; R=T.parent
P=R.parent/'week-3-20261108T170934Z'/'tutorial'
for id in ['PS2-DE-Q2','PS2-DE-Q3','PS2-DE-Q4','PS2-GT-Q1']:
    shutil.copyfile(P/f'question-{id}.tex',T/f'question-{id}.tex')
S=R/'snapshot/source/tutorials/2026-10-29_04/Tutorial 4 - slides.pdf'
doc=fitz.open(S); F=T/'figures'; F.mkdir(exist_ok=True)
ledger=[]
for num in [8,9,11,12,25]:
    clip=fitz.Rect(225,43,398,207) if num!=25 else fitz.Rect(195,60,427,235)
    copy=fitz.open(); copy.insert_pdf(doc,from_page=num-1,to_page=num-1)
    pg=copy[0]
    # Remove only source text; retain all original vector linework and fills.
    for block in pg.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            for span in line['spans']: pg.add_redact_annot(fitz.Rect(span['bbox']),fill=False)
    pg.apply_redactions(images=0,graphics=0,text=0)
    out=fitz.open(); p=out.new_page(width=clip.width,height=clip.height)
    p.show_pdf_page(p.rect,copy,0,clip=clip)
    out.save(F/f'p{num:03}-art.pdf')
    labels=[]
    if num in [8,9,11,12]:
        for b in doc[num-1].get_text('blocks'):
            rect=fitz.Rect(b[:4]); text=b[4].strip()
            if rect.x0>225 and rect.y1<210:
                text={'low C':r'low $C$','high C':r'high $C$','low d':r'low $d$','high d':r'high $d$'}.get(text,text)
                x=(rect.x0+rect.x1)/2-clip.x0; y=clip.y1-(rect.y0+rect.y1)/2
                rotate=90 if text=='Log Quantity' else (48 if text in ['Supply',r'low $C$',r'high $C$'] else -48 if text in ['Demand',r'low $d$',r'high $d$'] else 0)
                labels.append((x,y,text,rotate))
    else:
        labels=[(19,166,r'Price $p$',0),(190,7,r'Quantity $y$',0),(45,96,r'$P_D^B(y)$',0),(77,136,r'$P_D^A(y)$',0),(195,157,r'$P_S^A(y)=P_S^B(y)$',0),(10,87,r'$p_A$',0),(10,68,r'$p_B$',0),(134,9,r'$y_A$',0),(115,9,r'$y_B$',0)]
    tex=['% Original source vector artwork; all text replaced with selectable native labels.',r'\begingroup\setlength{\unitlength}{1bp}',r'\resizebox{.64\linewidth}{!}{\begin{picture}('+f'{clip.width:.2f},{clip.height:.2f}'+')',r'\put(0,0){\includegraphics{tutorial/figures/p'+f'{num:03}'+r'-art.pdf}}']
    for x,y,text,rot in labels:
        tex.append(r'\put('+f'{x:.2f},{y:.2f}'+r'){\makebox(0,0){\rotatebox{'+str(rot)+r'}{\fontsize{7}{8}\selectfont '+text+'}}}')
    tex.extend([r'\end{picture}}\endgroup',''])
    (F/f'p{num:03}.tex').write_text('\n'.join(tex))
    ledger.append({'id':f'T4-F{num:03}','source':str(S),'page':num,'crop_points':list(clip),'artwork':f'tutorial/figures/p{num:03}-art.pdf','native_labels':f'tutorial/figures/p{num:03}.tex','art_sha256':hashlib.sha256((F/f'p{num:03}-art.pdf').read_bytes()).hexdigest(),'method':'Original source vector paths/fills retained; all original text redacted without touching graphics; native selectable labels overlaid. No slide screenshots.','consolidates_pages':[25,26,27] if num==25 else [num]})
(T/'figure-provenance.json').write_text(json.dumps(ledger,indent=2))
print('4 prior question fragments copied; 5 original vector figures extracted with native labels')
