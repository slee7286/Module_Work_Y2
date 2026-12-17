"""Assemble verified weekly PDF bodies without regenerating or moving the reviewed runs."""
import hashlib
import html
import json
import re
import tempfile
from pathlib import Path

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT/'weekly-campaign-20261204.json'
ARCHIVE = ROOT/'archive'/'legacy-generated'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def page_digest(page):
    return hashlib.sha256(page.get_pixmap(matrix=pdf.Matrix(.45, .45), alpha=False).samples).hexdigest()


def assemble(weeks, full, target):
    title = 'Econometrics 1: Weeks 1–10'
    doc = pdf.open()
    front = doc.new_page(width=595.28,height=841.89)
    front.insert_text((55,80),'Econometrics 1',fontsize=32,color=(.09,.19,.32))
    front.insert_text((55,115),'Weeks 1–10  |  '+('Cited edition' if full else 'Study edition'),fontname='hebo',fontsize=16)
    front.insert_text((55,147),'Autumn term 2026',fontsize=12)
    front.insert_text((55,203),'Contents',fontname='hebo',fontsize=18)
    toc, checks, labels, rows = [], [], [], []
    labels.append(dict(startpage=0,prefix='Contents'))
    expected_pages = 1
    for week, folder in weeks:
        src=folder/f'Econometrics_1_Week_{week}{"_FULL" if full else ""}.pdf'
        evidence=json.loads(src.with_suffix('.evidence.json').read_text())
        expected_hash=evidence['pdf_sha256'] if week==1 else evidence['pdf']['sha256']
        assert sha(src)==expected_hash, src
        with pdf.open(src) as weekly:
            assert 'Contents' in weekly[1].get_text(), src
            marks=weekly.get_toc()
            assert marks[0][0]==1 and marks[0][2]==3 and marks[0][1].startswith(f'Lecture {week}: '),src
            topic=re.sub(r' \([^()]+\)$','',marks[0][1].split(': ',1)[1])
            start=len(doc)
            toc.append([1,f'Week {week}: {topic}',start+1])
            labels.append(dict(startpage=start,prefix=f'W{week}-',style='D',firstpagenum=1))
            for level,text,page in marks:
                assert 3<=page<=len(weekly),(src,text,page)
                toc.append([level+1,text,start+page-2])
            doc.insert_pdf(weekly,from_page=2,links=True)
            expected_pages += len(weekly)-2
            rows.append((week,topic,start))
            checks.append({'week':week,'topic':topic,'weekly_pdf':src.relative_to(ROOT).as_posix(),'input_sha256':expected_hash,'first_physical_page':start+1,'last_physical_page':len(doc)})
    front=doc[0]
    for week,topic,start in rows:
        y=248+40*(week-1)
        front.draw_line((55,y+12),(540,y+12),color=(.84,.88,.92),width=.6)
        front.insert_text((55,y),f'Week {week}',fontname='hebo',fontsize=12,color=(.09,.25,.48))
        front.insert_text((131,y),topic,fontsize=12,color=(.09,.19,.32))
        front.insert_text((505,y),str(start+1),fontsize=11)
        front.insert_link({'kind':pdf.LINK_GOTO,'from':pdf.Rect(53,y-18,542,y+10),'page':start})
    front.insert_text((55,667),'Page numbers at right refer to this PDF. Printed page numbers restart each week.',fontsize=10)
    front.insert_text((55,685),'Weeks 7 and 9 have tutorial questions without supplied solutions; Week 10 is lecture-only.',fontsize=10)
    doc.set_toc(toc)
    doc.set_page_labels(labels)
    doc.set_metadata(dict(title=title,subject='Cited edition' if full else 'Study edition'))
    doc.save(target,garbage=4,deflate=True)
    doc.close()
    with pdf.open(target) as out:
        assert len(out)==expected_pages and out.get_toc()==toc
        assert [l['page'] for l in out[0].get_links()]==[r[2] for r in rows]
        for check in checks:
            with pdf.open(ROOT/check['weekly_pdf']) as weekly:
                for src_idx,dst_idx in enumerate(range(check['first_physical_page']-1,check['last_physical_page']),2):
                    assert weekly[src_idx].get_text()==out[dst_idx].get_text(),(check['week'],src_idx,'text')
                    assert page_digest(weekly[src_idx])==page_digest(out[dst_idx]),(check['week'],src_idx,'render')
    return {'file':target.name,'pages':expected_pages,'sha256':sha(target),'weeks':checks}


def main():
    campaign=json.loads(CAMPAIGN.read_text())
    weeks=[(i,Path(campaign['weeks'][str(i)]['run'])) for i in range(1,11)]
    protected={'runs','transcripts',CAMPAIGN.name}
    legacy=sorted(p for p in ROOT.iterdir() if p.name not in protected)
    assert legacy and all(p.name.startswith('Econometrics-1_MASTER') or p.name in {'CORRECTIONS_TEMPLATE.txt','HUMAN_REVIEW.txt','checkpoints','generation-report.json','notes','review-issues.json','review-previews','snapshot'} for p in legacy),[p.name for p in legacy]
    assert not ARCHIVE.exists()
    names=['Econometrics_1_Weeks_1-10.pdf','Econometrics_1_Weeks_1-10_FULL.pdf']
    with tempfile.TemporaryDirectory(prefix='.consolidate-',dir=ROOT) as scratch:
        stage=Path(scratch)
        results=[assemble(weeks,full,stage/name) for full,name in zip((False,True),names)]
        rows=[]
        for clean,cited in zip(results[0]['weeks'],results[1]['weeks']):
            rows.append('<li>'+html.escape(clean['topic'])+f' — <a href="{html.escape(clean["weekly_pdf"],quote=True)}">Study</a> · <a href="{html.escape(cited["weekly_pdf"],quote=True)}">Cited</a></li>')
        index='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Econometrics 1 notes</title><style>body{max-width:45rem;margin:3rem auto;padding:0 1rem;font:18px/1.65 system-ui}</style><h1>Econometrics 1: Weeks 1–10</h1><p><a href="Econometrics_1_Weeks_1-10.pdf">Complete study PDF</a> · <a href="Econometrics_1_Weeks_1-10_FULL.pdf">Complete cited PDF</a></p><h2>Individual weeks</h2><ol>'''+ '\n'.join(rows)+'</ol><p>Weeks 7 and 9 have tutorial questions but no supplied solutions. Week 10 is lecture-only.</p></html>\n'
        (stage/'index.html').write_text(index)
        assert len(re.findall('href="([^"]+)"',index))==22
        assert all((stage/x).is_file() or (ROOT/x).is_file() for x in re.findall('href="([^"]+)"',index))
        ARCHIVE.mkdir(parents=True)
        moved=[]
        try:
            for p in legacy:
                p.rename(ARCHIVE/p.name)
                moved.append(p)
            for name in [*names,'index.html']:
                (stage/name).rename(ROOT/name)
        except OSError:
            for p in reversed(moved):
                (ARCHIVE/p.name).rename(p)
            raise
    assert all((ARCHIVE/p.name).exists() for p in legacy)
    assert all(sha(ROOT/r['file'])==r['sha256'] for r in results)
    (ROOT/'runs'/'consolidation-verification.json').write_text(json.dumps({'outputs':results,'archived': [p.name for p in legacy],'archived_to':str(ARCHIVE),'verification':'All preserved pages match source PDF extracted text and rendered pixels at 0.45 scale; 10 chapter links checked per edition.'},ensure_ascii=False,indent=2)+'\n')
    print([(r['file'],r['pages']) for r in results],len(legacy),'archive entries', sorted(p.name for p in ROOT.iterdir()))


if __name__=='__main__':
    main()
