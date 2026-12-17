"""Close only week 4 after passing real artifact and visual checks."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json

ROOT=Path(__file__).resolve().parent
MODULE=ROOT.parents[2]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def main():
    report=json.loads((ROOT/'generation-report.json').read_text())
    verification=json.loads((ROOT/'final-verification.json').read_text())
    mathematical=json.loads((ROOT/'parent-mathematical-checks.json').read_text())
    visual=json.loads((ROOT/'pdf-review/visual-review.json').read_text())
    assert verification['status']==mathematical['status']==visual['status']=='passed'
    assert not verification['failures'] and not mathematical['failures']
    for k in ('lecture','tutorial'):assert sha(ROOT/k/'body.tex')==verification['body_sha256'][k]
    assert {x['pdf']:x['sha256'] for x in verification['artifacts']}==visual['pdf_sha256']
    for item in visual['images']:assert sha(item['path'])==item['sha256']
    for artifact in verification['artifacts']:assert sha(artifact['pdf'])==artifact['sha256']
    now=datetime.now(timezone.utc).isoformat()
    report.update({'status':'completed','completed_at':now,'final_verification':str(ROOT/'final-verification.json'),
                   'mathematical_checks':str(ROOT/'parent-mathematical-checks.json'),
                   'visual_review':str(ROOT/'pdf-review/visual-review.json')})
    save(ROOT/'generation-report.json',report)
    verification['visual_review']=visual
    save(ROOT/'final-verification.json',verification)
    artifacts=verification['artifacts'];source=report['sources']
    clean=next(x for x in artifacts if Path(x['pdf']).parent==ROOT and x['edition']=='clean')
    full=next(x for x in artifacts if Path(x['pdf']).parent==ROOT and x['edition']=='full')
    lines=['Machine Learning — Week 4','',f'Clean study notes ({clean["pages"]} pages):',clean['pdf'],'',f'Full evidence edition ({full["pages"]} pages):',full['pdf'],'',
           'Matching lecture-only and tutorial-only clean/full PDFs are in lecture/ and tutorial/.',
           'Editable LaTeX and all build, source-coverage, question/answer, mathematical and visual checks remain in this run.','',
           'Scope and preservation:',
           f'  {len(source)} frozen source files; original files remain unchanged.',
           f'  {sum(r.get("pages",0) for r in source if r["component"]=="lecture")} lecture slide pages and {sum(r.get("lines",0) for r in source if r["role"]=="lecture_transcript")} transcript lines accounted for.',
           f'  {sum(r.get("pages",0) for r in source if r["component"]=="tutorial")} tutorial PDF pages including native code transcriptions.',
           '  Native question, equation and code text; only genuine artwork is retained as figures.',
           '  Each complete question is followed by its explicitly labelled answer.',
           '  Supplied official solutions and independent supplementary reasoning are distinguished.',
           '  Source inconsistencies and substantive qualifications are recorded, not silently erased.',
           '  All original and previous-week note editions remain intact.','',
           'Checks:',f'  {verification["check_count"]} final artifact checks passed across all six PDFs.',
           f'  {mathematical["check_count"]} independent mathematical sanity checks passed; finite tests are not proofs.',
           '  Lecture and tutorial author checks passed. Representative final layouts and detailed mathematics/code were inspected visually.',
           '  No overfull boxes, missing output glyphs or out-of-page text spans were detected.',
           '  Human source review is still appropriate; these checks do not certify every statement as infallible.','',
           'Dates: 26 and 29 October 2026 follow the source event folders. Lecture PDFs say EFDS 2026; PS3 PDFs retain EFDS 2025 headers; the full edition/audit records this provenance mismatch.','',
           'Week 5 has not started and requires a new explicit go-ahead.','']
    (ROOT/'README.txt').write_text('\n'.join(lines))
    campaign_path=MODULE/'generated/week-2-to-5-campaign-20261106.json'
    campaign=json.loads(campaign_path.read_text())
    assert all(campaign['weeks'][str(w)]['generation_started'] is False for w in (5,))
    campaign['weeks']['4'].update({'status':'completed','completed_at':now,'run':str(ROOT),'clean_pdf':clean['pdf'],'full_pdf':full['pdf']})
    campaign['weeks']['5']['status']='awaiting_permission';campaign['last_completed_week']=4
    campaign['next_permission_question']='May I generate week 5 now?'
    save(campaign_path,campaign)
    print(json.dumps({'status':'completed','clean':clean,'full':full,'next_week':5,'permission_required':True},indent=2))

if __name__=='__main__':main()
