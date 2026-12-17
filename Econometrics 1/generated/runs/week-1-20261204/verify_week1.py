from pathlib import Path
import re, json, subprocess, hashlib, unicodedata
import pymupdf as pdf
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
manifest = json.loads((root/'source-manifest.json').read_text())
report_path = root/'generation-report.json'
report = json.loads(report_path.read_text())
assert len(report['outputs']) == len(set(report['outputs'])) == 6

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def squash(s): return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))
for key, src in manifest['inputs'].items():
    assert sha(root/src['snapshot']) == src['sha256'], key
    assert sha(root.parents[2]/src['path']) == src['sha256'], key
assert sha(root/'class01_code.R') == manifest['inputs']['code']['sha256']
code = (root/'class01_code.R').read_text()
review = []
for kind in ('lecture', 'tutorial'):
    ledger = json.loads((root/f'{kind}-coverage.json').read_text())
    assert sha(root/ledger['body']['path']) == ledger['body']['sha256']
    figs = ledger.get('figures', ledger.get('figure_assets'))
    assert len(figs) == (11 if kind == 'lecture' else 3)
qs = ledger['pairs']
preview_dir = root/'pdf-review'
preview_dir.mkdir(exist_ok=True)
for name in report['outputs']:
    f = root/name
    log = f.with_suffix('.log').read_text(errors='replace')
    assert not re.search(r'Overfull \\[|Overfull \\[hv]box|Missing character|undefined references|LaTeX Warning', log, re.I), name
    provenance = json.loads(f.with_suffix('.evidence.json').read_text())
    assert sha(f) == provenance['pdf_sha256']
    assert sha(f.with_suffix('.tex')) == provenance['latex_sha256']
    assert all(sha(root/x['path']) == x['sha256'] for x in provenance['assets'])
    doc = pdf.open(f)
    pages = subprocess.check_output(['pdftotext','-layout',f,'-'], text=True).split('\f')[:-1]
    assert len(doc) == len(pages) and 'Contents' in pages[1] and len(doc[1].get_links()) >= 7
    assert all(p.strip() for p in pages)
    full = name.endswith('_FULL.pdf')
    text = '\n'.join(pages[2:])
    citations = re.findall(r'\[(?:slides|acex|icbs|solutions|questions|code),',text)
    assert (len(citations) > 0) == full and ('Source key' in text) == full
    if not full:
        assert not re.search(r'\bsources?/|\[REVIEW:|unrendered|actual meeting date was not independently',text)
    item = {'pdf':name,'pages':len(doc),'citation_count':len(citations),'toc_links':len(doc[1].get_links())}
    if 'tutorial' in provenance['components']:
        labels = list(re.finditer(r'Supplied class solution\.',text,re.I))
        marks = list(re.finditer(r'\bQuestion\.',text))
        assert len(labels) == len(marks) == len(qs) == 6, (name,len(labels),len(marks))
        assert all(q.start() < a.start() < (marks[i+1].start() if i<5 else len(text)) for i,(q,a) in enumerate(zip(marks,labels)))
        # Strip only the known running header and final folio on each page.
        code_pages = [re.sub(r'(?m)^\s*Econometrics 1[ \t]+Study notes[ \t]*$', '', p) for p in pages[2:]]
        code_text = '\n'.join(re.sub(r'\n[ \t]*\d+[ \t]*\s*$', '', p) for p in code_pages)
        normalized = squash(code_text[code_text.index('Supplied R script'):])
        assert squash(code) in normalized, (name,'R code printable text mismatch')
        item['question_answer_pairs'] = len(qs)
        item['r_script_printable_text_verified'] = True
        if full:
            def first_page(token): return next(i for i,p in enumerate(pages,1) if i>2 and token in p)
            review.append({'pdf':name,'physical_pages':{q['id']:first_page(q['id']) for q in qs},'source_pairs':[{k:q[k] for k in ('id','question_pages','solution_pages')} for q in qs]})
    for offset in range(0,len(doc),12):
        group = list(doc)[offset:offset+12]
        sheet = Image.new('RGB',(1200,435*((len(group)+3)//4)),'#d9e1e8')
        draw = ImageDraw.Draw(sheet)
        for i,page in enumerate(group):
            pix = page.get_pixmap(matrix=pdf.Matrix(.47,.47),alpha=False)
            a = Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            x,y=(i%4)*300+9,(i//4)*435+22
            sheet.paste(a,(x,y))
            draw.text((x,y-16),str(page.number+1),fill='black')
        sheet.save(preview_dir/(f.stem+'-'+str(offset+1)+'.png'))
    print(json.dumps(item))
    report.setdefault('checks',[]).append(item)
report['checks'] = report['checks'][-6:]
report['status']='compiled; automated artifact checks passed'
report_path.write_text(json.dumps(report,indent=2)+'\n')
(root/'review-queue.json').write_text(json.dumps({'pairing':review,'open_items':[{'item':'Actual Class 1 date not independently confirmed', 'sources':['questions p. 2 (8 October)','solutions/code staging folder 2026-10-16_01']},{'item':'Exact winsorisation thresholds unavailable','sources':['slides pp. 63–66','both caption streams; see lecture-coverage.json']},{'item':'B’s three stars disagree with normal test using the rounded reported values','sources':['questions pp. 3–4','solutions pp. 5–6','numeric-checks.json']}]},indent=2,ensure_ascii=False)+'\n')
