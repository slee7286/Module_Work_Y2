"""Compare a compiled pair to the reviewed edition, including every printed destination."""
from pathlib import Path
import json, hashlib, os, sys, collections, re
import pymupdf as fitz
from PIL import Image

here=Path(__file__).resolve().parent
prior=here.parent/'complete-20261213'/'book01'
generated=here.parents[1]
stem='Corporate_Finance_and_Capital_Markets_Complete'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,obj): p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def read(p): return json.loads(p.read_text())

def check(pub,tag,preview):
    book=stem+tag+'.pdf'
    old=fitz.open(prior/'publication'/book)
    doc=fitz.open(pub/book)
    toc=doc.get_toc(False)
    first=toc[0][2]-1
    was=old.get_toc()[0][2]-1
    assert [(a,b) for a,b,_,_ in toc]==[(a,b) for a,b,_ in old.get_toc()]
    assert [c-first+was for a,b,c,_ in toc if a==1]==[c for a,b,c in old.get_toc() if a==1]
    assert len(doc)-first==len(old)-was
    stats=collections.Counter(x[0] for x in toc)
    assert stats=={1:34,2:166,3:277}
    targets={m['nameddest']:(p-1,t) for depth,t,p,m in toc if depth<=2}
    assert len(targets)==stats[1]+stats[2]
    names=doc.resolve_names()
    def missing_heads(document):
        errors=[]
        words={}
        for depth,title,p,link in document.get_toc(False):
            if p not in words:words[p]=document[p-1].get_text('words')
            num=link['nameddest'].split('.',1)[1]; y=document[p-1].rect.height-link['to'].y
            if not any(x[4]==num and x[0]<67 and abs(x[1]-y)<25 for x in words[p]):
                errors.append((num,p,title))
        return errors
    before,after=missing_heads(old),missing_heads(doc)
    print('Bookmarks not at their actual headings (before / after)',len(before),len(after),flush=True)
    assert not after,after[:3]
    for depth,t,p,m in toc:
        assert names[m['nameddest']]['page']==p-1 and 1<=p<=len(doc)
    printed={};folios={};order=[];boundaries=[]
    for i in range(1,first):
        page=doc[i];ids=[]
        for a in page.get_links():
            key=a['nameddest'];idx,title=targets[key]
            assert idx==a['page'] and idx>=first
            if key not in printed: order.append(key)
            printed.setdefault(key,[]).append(i); ids.append(key)
            box=a['from']
            if box.x0>490:
                shown=page.get_textbox(box+(-.2,0,.2,0)).strip()
                assert shown==str(idx+1-first),(i,key,shown,idx+1-first)
                assert key not in folios
                folios[key]=shown
        assert ids,(i,'empty contents page')
        boundaries.append([i+1,ids[0],ids[-1],len(set(ids))])
    print(book,'pages',len(doc),'contents',len(printed),'of',len(targets),boundaries,flush=True)
    assert order==list(targets),f'Expected {len(targets)} distinct section and topic links, got {len(printed)}'
    assert list(folios)==order and all(len(ls)>=2 and len(set(ls))==1 for ls in printed.values())
    for key in order:
        if key.startswith('section.') and 'sub'+key+'.1' in printed:
            assert printed[key][0]==printed['sub'+key+'.1'][0],('stranded heading',key)
    different_text=[];different_pixels=[]
    for j in range(len(doc)-first):
        a=old[j+was]; b=doc[j+first]
        if a.get_text()!=b.get_text():different_text.append(j+1)
        matrix=fitz.Matrix(.85,.85)
        if a.get_pixmap(matrix=matrix).digest!=b.get_pixmap(matrix=matrix).digest:different_pixels.append(j+1)
    print('Body folios with text or pixel differences:',different_text[:8],different_pixels[:8],flush=True)
    # Three extra front pages can reflow line and page breaks. Require identical
    # editable content, rendered characters within each chapter and chapter starts.
    def body(folder):
        tex=(folder/(stem+tag+'.tex')).read_text().split(r'\pagenumbering{arabic}',1)[1]
        return [s for s in tex.splitlines() if s.strip() and not s.startswith(r'\addtocontents{toc}')]
    assert body(prior/'publication')==body(pub)
    def chapter_text(document):
        starts=[p-1 for depth,title,p in document.get_toc() if depth==1]+[len(document)]
        return [re.sub(r'\s+','',''.join(document[i].get_text(clip=fitz.Rect(0,45,600,795)) for i in range(a,b))) for a,b in zip(starts,starts[1:])]
    assert chapter_text(old)==chapter_text(doc)
    assert old[0].get_pixmap().digest==doc[0].get_pixmap().digest
    if preview:
        thumb=Image.new('RGB',(3*405,((first+1)//3)*573),'#cdd5d5')
        for j in range(first-1):
            pm=doc[j+1].get_pixmap(matrix=fitz.Matrix(.673,.673))
            thumb.paste(Image.frombytes('RGB',(pm.width,pm.height),pm.samples),((j%3)*405,(j//3)*573))
        thumb.save(Path(os.environ['TMPDIR'])/('cf-contents'+tag+'.png'))
    return dict(pages=len(doc),old_pages=len(old),printed_entries=len(printed),contents_link_count=sum(map(len,printed.values())),depths=dict(stats),body_pages=len(doc)-first,chapters_with_identical_content=stats[1],reflowed_folios=different_text,render_changes=different_pixels,corrected_destinations=before,contents_boundaries=boundaries,first_physical=first+1,old_first_physical=was+1,old_to_new_chapter_offset=first-was,pdf=digest(pub/book),outline=doc.get_toc())

def main():
    folder=here/sys.argv[1] if len(sys.argv)>1 else None
    pub=folder/'publication' if folder else generated
    results={tag or 'study':check(pub,tag,bool(folder)) for tag in ('','_FULL')}
    assert [x[:2] for x in results['study']['outline']]==[x[:2] for x in results['_FULL']['outline']]
    if folder:
        figures=sorted((pub/'figures').iterdir());assert len(figures)==98
        assert {p.name:digest(p) for p in figures}=={p.name:digest(p) for p in (prior/'publication'/'figures').iterdir()}
        assert read(folder/'checks.json')['status']=='checks-passed'
        dump(folder/'verification.json',dict(full_scope=True,figures=len(figures),prior=str(prior),editions=results))
if __name__=='__main__': main()
