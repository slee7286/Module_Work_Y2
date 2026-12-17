from pathlib import Path
import pymupdf,json
R=Path(__file__).resolve().parent.parent
D=pymupdf.open(R/'snapshot/source/tutorials/2026-10-29_04/PS3_sol.pdf')
allblocks=[]
for pno,page in enumerate(D,1):
    lines=[]
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            ss=l['spans']
            if any('CMTT' in s['font'] for s in ss):
                lines.append((l['bbox'],''.join(s['text'] for s in ss)))
    lines.sort(key=lambda z:(round(z[0][1],1),z[0][0]))
    merged=[]
    for box,text in lines:
        if text.startswith('•') or text.lstrip().startswith('•'): continue
        if merged and abs(box[1]-merged[-1][0][1])<2:
            old,txt=merged[-1]
            merged[-1]=((old[0],old[1],box[2],max(old[3],box[3])),txt+' '*max(1,round((box[0]-old[2])/6.15))+text)
        else: merged.append((box,text))
    lines=merged
    groups=[]
    for box,text in lines:
        if not groups or box[1]-groups[-1][-1][0][1]>35: groups.append([])
        groups[-1].append((box,text))
    for i,g in enumerate(groups,1):
        x0=min(z[0][0] for z in g); unit=6.15
        out=[];last=None
        for box,text in g:
            if last is not None and box[1]-last>20:out.append('')
            out.append(' '*max(0,round((box[0]-x0)/unit))+text)
            last=box[1]
        block={'id':f'sol-p{pno}-{i}','page':pno,'text':'\n'.join(out)}
        allblocks.append(block)
        print(block['id'],repr(block['text']))
(R/'tutorial/source-code.json').write_text(json.dumps(allblocks,ensure_ascii=False,indent=2))
