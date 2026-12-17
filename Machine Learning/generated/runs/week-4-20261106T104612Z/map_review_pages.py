"""Map complete tutorial pairs to final physical pages (cover = page 1)."""
from pathlib import Path
import json,re,unicodedata,hashlib
import pymupdf
R=Path(__file__).resolve().parent
norm=lambda text:re.sub(r'\s+',' ',unicodedata.normalize('NFKC',text)).strip()
body=(R/'tutorial/body.tex').read_text()
ledger=json.loads((R/'tutorial/practice-pairing.json').read_text())
pairs=[]
for pair in ledger['pairs']:
    start=body.index('% PAIR '+pair['id']+'\n')
    section=body[start:body.index('% ENDPAIR '+pair['id']+'\n')]
    heading=re.search(r'\\subsubsection\{([^}]+)\}',section)[1]
    pairs.append({'id':pair['id'],'heading':heading,'question_source':pair.get('question_source'),'answer_source':pair.get('answer_source'),'authority':pair.get('authority'),'final_pdf_pages':{}})
for artifact in json.loads((R/'generation-report.json').read_text())['compiled']:
    path=Path(artifact['pdf'])
    if path.parent.name=='lecture':continue
    with pymupdf.open(path) as doc:
        texts=[norm(p.get_text()) for p in doc]
        starts=[]
        for pair in pairs:
            hits=[i+1 for i,text in enumerate(texts) if i>=2 and pair['heading'] in text]
            assert hits,(path,pair['heading'])
            starts.append(hits[0])
        assert starts==sorted(starts)
        for i,pair in enumerate(pairs):
            end=starts[i+1] if i+1<len(pairs) else len(doc)
            pair['final_pdf_pages'][str(path)]={'start':starts[i],'end_inclusive':end,'boundary_note':'End may share a physical page with the following pair.'}
issues={k:json.loads((R/k/'review-gaps.json').read_text()) for k in ('lecture','tutorial')}
report={'status':'mapped','page_convention':'Physical PDF page; cover = page 1','pairs':pairs,'source_discrepancies':issues,'pdf_sha256':{x['pdf']:x['sha256'] for x in json.loads((R/'generation-report.json').read_text())['compiled']},'scope_limits':['Source discrepancies remain resolved/qualified as recorded; examination-mark arithmetic is still contradictory and both transcripts end mid-discussion.','Final visual inspection is representative, not a line-by-line certification of every page.']}
(R/'review-queue.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'mapped','pairs':len(pairs),'pdfs':4}))
