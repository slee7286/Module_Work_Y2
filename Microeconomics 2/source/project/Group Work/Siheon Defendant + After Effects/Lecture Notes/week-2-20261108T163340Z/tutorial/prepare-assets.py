from pathlib import Path
import json, hashlib, pymupdf as fitz
R=Path(__file__).resolve().parent.parent
T=R/'tutorial'; F=T/'figures'; F.mkdir(exist_ok=True)
S='source/tutorials/2026-10-15_02/tutorial 2 slides.pdf'
doc=fitz.open(R/'snapshot'/S)
def esc(s):
    return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}.get(c,c) for c in s)
crops={15:(70,40,380,218),16:(70,40,380,218),17:(70,40,380,218),18:(70,40,380,218),19:(70,39,380,220),20:(15,35,440,151),25:(230,130,451,170),26:(230,70,451,170),27:(220,90,440,200),28:(230,70,451,216),29:(10,42,453,143),30:(15,42,435,108)}
ledger=[]
for num,box in crops.items():
    p=doc[num-1]; crop=fitz.Rect(box); spans=[]
    for b in p.get_text('dict')['blocks']:
        if b['type']!=0: continue
        for line in b['lines']:
            for sp in line['spans']:
                if crop.contains(fitz.Rect(sp['bbox'])):
                    # The diagrams have different heights within shared rows.
                    if num==29 and sp['bbox'][0]>300 and sp['bbox'][1]>105: continue
                    if num==30 and sp['bbox'][0]<230 and sp['bbox'][1]>75: continue
                    spans.append((sp,line['dir']))
    clean=fitz.open(); clean.insert_pdf(doc,from_page=num-1,to_page=num-1); cp=clean[0]
    for b in cp.get_text('blocks'): cp.add_redact_annot(fitz.Rect(b[:4]),fill=False)
    cp.apply_redactions(images=0,graphics=0,text=0)
    out=fitz.open(); op=out.new_page(width=crop.width,height=crop.height); op.show_pdf_page(op.rect,clean,0,clip=crop)
    pdf=F/f'p{num:03}-art.pdf'; out.save(pdf)
    assert not out[0].get_text().strip(), (num,out[0].get_text())
    tex=[r'\begingroup\setlength{\unitlength}{1bp}',rf'\resizebox{{\linewidth}}{{!}}{{\begin{{picture}}({crop.width:.3f},{crop.height:.3f})',rf'\put(0,0){{\includegraphics{{tutorial/figures/{pdf.name}}}}}']
    for sp,direction in spans:
        x,y=sp['origin']; x-=crop.x0; y=crop.y1-y
        size=sp['size']; text=esc(sp['text']).replace('→',r'$\to$').replace('←',r'$\leftarrow$'); label=rf'{{\fontspec{{Nimbus Sans}}\fontsize{{{size:.3f}}}{{{size*1.15:.3f}}}\selectfont {text}}}'
        if abs(direction[1])>.5:
            angle=90 if direction[1]<0 else -90
            x=sp['bbox'][0]-crop.x0; y=crop.y1-sp['bbox'][3]
            label=rf'\rotatebox{{{angle}}}{{{label}}}'
        tex.append(rf'\put({x:.3f},{y:.3f}){{\makebox(0,0)[lb]{{{label}}}}}')
    tex.append(r'\end{picture}}\endgroup')
    tx=F/f'p{num:03}.tex';tx.write_text('\n'.join(tex)+'\n')
    ledger.append({'id':f'T2-F{num:03}','source':S,'physical_page':num,'crop_bp':list(box),'artwork':str(pdf.relative_to(R)),'native_labels':str(tx.relative_to(R)),'labels':[s['text'] for s,d in spans],'method':'Original PDF vector artwork cropped; all source text redacted with graphics/images retained; source labels retypeset natively at original coordinates. No diagram redrawing.','sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()})
(T/'figure-provenance.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+'\n')
# Reuse authorised Week 1 question transcription, never the deferred solutions.
W=R.parent/'week-1-20261108T160556Z'/'tutorial'; old=json.loads((W/'practice-pairing.json').read_text())
q1=next(p for p in old['pairs'] if p['id']=='PS1-Q1')
(T/'question-PS1-Q1.tex').write_text((W/'question-PS1-Q1.tex').read_text())
# Week 2 intentionally supplies only Q2(a), not Q2(b)--(d).
q2=next(p for p in old['pairs'] if p['id']=='PS1-Q2')
text=q2['complete_question'].split(' Suppose you charge the optimal price')[0]
(T/'question-PS1-Q2a.tex').write_text(esc(text)+'\n')
print(json.dumps({'figures':len(ledger),'questions_reused':['PS1-Q1','PS1-Q2a'],'source_pages':len(doc)},indent=2))
