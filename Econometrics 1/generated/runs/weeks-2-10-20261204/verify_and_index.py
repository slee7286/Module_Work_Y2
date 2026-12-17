from html import escape
import json
import re
import subprocess
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw
from weekly_build import RUN, ROOT, digest, dump, squash

rows = []
for n in range(2, 11):
    d = RUN/f'week-{n:02}'
    report = json.loads((d/'generation-report.json').read_text())
    manifest = json.loads((d/'source-manifest.json').read_text())
    assert len(report['outputs']) == (2 if n==10 else 6)
    for record in manifest['provided_inputs'].values():
        assert digest(ROOT/record['path']) == digest(d/record['snapshot']) == record['sha256']
    l = json.loads((d/'lecture-coverage.json').read_text())
    assert digest(d/'lecture.tex') == l['body']['sha256']
    t = json.loads((d/'tutorial-coverage.json').read_text()) if n<10 else {}
    qas = t.get('pairs',t.get('exercises',[]))
    if t:
        assert digest(d/'tutorial.tex') == (t.get('body_sha256') or t['body']['sha256'])
    answers = len(qas) if n not in (7,9) else 0
    physical = {}
    sheet = Image.new('RGB',(1250, 380*len(report['outputs'])), '#e2e8f0')
    draw = ImageDraw.Draw(sheet)
    for k,out in enumerate(report['outputs']):
        f=d/out['pdf']['path']
        assert digest(f)==out['pdf']['sha256'] and not out['compiler_diagnostics'], (n,f)
        with pymupdf.open(f) as pdf:
            assert len(pdf)==out['pages'] and len(pdf[1].get_links()) >= 2
            pages=subprocess.check_output(['pdftotext','-layout',f,'-'],text=True).split('\f')[:-1]
            selected = {0,1,2,len(pdf)-1}
            if 'tutorial' in out['components']:
                assert out['question_markers']==len(qas) and out['supplied_answer_markers']==answers, (n, f, out['question_markers'], out['supplied_answer_markers'])
                if answers:
                    assert out['paired_in_order'],(n,f)
                if n in (2,3,4,5):
                    assert out['complete_script_printable_sequence_found'],(n,f)
                if n in (6,9):
                    raw = (d/f'class{n:02}-console.txt').read_text()
                    trimmed = []
                    for p in pages[2:]:
                        p = re.sub(r'(?m)^\s*Econometrics 1[ \t]+Study notes[ \t]*$', '', p)
                        trimmed.append(re.sub(r'\n[ \t]*\d+[ \t]*\s*$', '', p))
                    assert squash(raw) in squash('\n'.join(trimmed)),(n,f,'console')
                starts = []
                for q in qas:
                    heading=q.get('id',q.get('exercise'))
                    pos=next((i+1 for i,p in enumerate(pages) if i>=2 and squash(heading).lower() in squash(p).lower()),None)
                    starts.append({'exercise':heading,'physical_page':pos,'question_source_pages':q.get('question_pages',q.get('question_physical_pages')),'solution_source_pages':q.get('solution_pages',q.get('solution_physical_pages'))})
                physical[f.name]=starts
                p0=next(i for i,p in enumerate(pages) if i>=2 and re.search(rf'Class {n}:',p))
                selected.add(p0)
                if p0>2: selected.add(p0-1)
            if len(selected)<6:
                selected.add(len(pdf)//2)
            draw.text((5,k*380+2),f.name,fill='black')
            for j,i in enumerate(sorted(selected)[:6]):
                page=pdf[i]
                pix=page.get_pixmap(matrix=pymupdf.Matrix(.32,.32),alpha=False)
                x,y=5+j*207,k*380+26
                draw.text((x,y-13),str(i+1),fill='black')
                sheet.paste(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),(x,y))
    sheet=sheet.crop((0,0,1250,380*(len(report['outputs'])-1)+305))
    sheet.save(d/'layout-review.png')
    dump(d/'review-queue.json',{'physical_pages':physical,'staged_gaps':report['gaps'],'lecture_audit':'lecture-coverage.json','tutorial_audit':'tutorial-coverage.json' if t else None})
    rows.append({'week':n,'title':manifest['lecture_title'],'outputs':len(report['outputs']),'questions':len(qas),'supplied_solutions':answers,'gaps':report['gaps']})
assert sum(r['outputs'] for r in rows)==50
assert sum(r['questions'] for r in rows)==31 and sum(r['supplied_solutions'] for r in rows)==27
html=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Econometrics 1 notes</title><style>body{font:17px/1.55 system-ui;max-width:52rem;margin:3rem auto;padding:0 1rem}li{margin-block:.45rem}small{display:block}</style><h1>Econometrics 1: Weeks 2–10</h1><p>Open the study edition for reading or the cited edition for source references and review notes.</p><ol start="2">']
for r in rows:
    n=r['week']; base=f'week-{n:02}/Econometrics_1_Week_{n}'; gaps={7:'Tutorial questions only; no supplied solutions.',9:'Tutorial questions only; no supplied solutions.',10:'Lecture only; no Class 10 material staged.'}.get(n,'')
    html.append(f'<li>{escape(r["title"])} — <a href="{base}.pdf">Study PDF</a> · <a href="{base}_FULL.pdf">Cited PDF</a>'+ (f'<small>{gaps}</small>' if gaps else '')+'</li>')
html.append('</ol></html>')
(RUN/'index.html').write_text('\n'.join(html)+'\n')
dump(RUN/'verification.json',{'weeks':rows,'totals':{'pdfs':50,'questions':31,'supplied_solution_blocks':27},'repository_tests_passed':112,'visual_review':'Contact sheets generated; account for visual inspection separately.'})
print([(r['week'],r['outputs'],r['questions'],r['supplied_solutions']) for r in rows])
