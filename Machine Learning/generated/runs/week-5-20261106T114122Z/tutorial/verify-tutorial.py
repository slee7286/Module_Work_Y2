"""Verify native tutorial structure, supplied-code fidelity and compiled validation copies.
Never executes supplied teaching code. Run with the module-knowledge venv Python.
Optional positional PDF paths validate parent-integrated editions as well.
"""
from pathlib import Path
import json,re,hashlib,sys
import fitz
T=Path(__file__).resolve().parent;R=T.parent
checks=[]
def check(name,condition,detail=None):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
def load(name):return json.loads((T/name).read_text())
cov=load('coverage.json');pairs=load('practice-pairing.json')['pairs'];codes=load('source-code.json')['blocks'];body=(T/'body.tex').read_text()
check('source physical pages independently counted',sum(len(fitz.open(R/'snapshot'/name)) for name in sorted({p['source'] for p in cov['pages']}))==24)
check('coverage exact 24 distinct physical pages',len(cov['pages'])==24 and len({(p['source'],p['physical_page']) for p in cov['pages']})==24)
check('actual pairs separate from pages',len(pairs)==13 and cov['question_answer_pair_count']==13)
check('nine actual classroom questions',len([p for p in pairs if p['id'].startswith('CLASS')])==9)
check('classroom p1 not fabricated question',cov['pages'][14]['pair_ids']==[])
check('complete PS leaf subparts',sum(len(p['subpart_obligations']) for p in pairs[:4])==32)
check('19 complete ordered code blocks',len(codes)==19)
check('native fragment no documentclass',r'\documentclass' not in body)
check('no external fragment dependencies',not re.search(r'\\(?:input|include)\{',body))
check('all image paths confined to tutorial figures',all(x.startswith('tutorial/figures/') for x in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)))
# Every exact source-code string must be in a corresponding Verbatim block, in order.
native=re.findall(r'\\begin\{Verbatim\}[^\n]*\n(.*?)\\end\{Verbatim\}',body,re.S)
check('all Verbatim text exact including spaces and Unicode quotes',native==[c['text'] for c in codes])
for c in codes:check('code hash '+c['id'],hashlib.sha256(c['text'].encode()).hexdigest()==c['sha256'])
for p in pairs:
    check('complete question/answer present '+p['id'],p['complete_question'] in body and p['complete_answer'] in body and bool(p['complete_question']) and bool(p['complete_answer']))
    if p['id'].startswith('CLASS'):check('classroom authority '+p['id'],'not an official poll key' in p['answer_authority'])
# All originals remain unaltered: compare actual official printable code lines to source text.
source=fitz.open(R/'snapshot/source/tutorials/2026-11-05_05/PS4_sol.pdf')
for c in codes[:5]:
    extracted=source[c['physical_pages'][0]-1].get_text().splitlines()
    expected=[l.strip() for l in c['text'].splitlines() if l.strip()]
    # Original PDF encodes comments adjacent to code as separate text lines; compare printable
    # sequence after documented PDF line separation/indentation removal, preserving all other chars.
    a=''.join(''.join(extracted).split());b=''.join(''.join(expected).split())
    check('original supplied PDF printable code '+c['id'],b in a)
source.close()
report_pdfs=[]
pdfs=[Path(p) for p in sys.argv[1:]] or [T/'validation-full.pdf',T/'validation-clean.pdf']
for path in pdfs:
    doc=fitz.open(path);text='\n'.join(p.get_text() for p in doc)
    # fvextra code font size is constant in the local wrapper. For integrated editions, identify
    # it from a known code line rather than requiring a particular body font or scale.
    spans=[s for page in doc for block in page.get_text('dict')['blocks'] if 'lines'in block for line in block['lines'] for s in line['spans']]
    code_size=next(s['size'] for s in spans if s['text']=='import' and 'Mono' in s['font'])
    lines=[]
    char_width=code_size*.60205
    for page_i,page in enumerate(doc):
        rows={}
        for block in page.get_text('rawdict')['blocks']:
            for line in block.get('lines',[]):
                for span in line['spans']:
                    if 'Mono' not in span['font'] or abs(span['size']-code_size)>=.03:continue
                    for char in span['chars']:
                        if char['c'].isspace():continue
                        key=round(char['origin'][1],2)
                        rows.setdefault(key,[]).append((char['origin'][0],char['c']))
        for y,chars in sorted(rows.items()):
            chars.sort();origin=chars[0][0]; recovered={round((x-origin)/char_width):c for x,c in chars}
            value=''.join(recovered.get(i,' ') for i in range(max(recovered)+1))
            if '.ac.uk' in value or value.startswith('source/tutorials/'):continue
            lines.append((page_i+1,value,origin,chars[-1][0]+char_width))
    # Optional source metadata can use the same monospaced size before the first code block.
    first_code=next(i for i,line in enumerate(lines) if line[1]=='import numpy as np')
    lines=lines[first_code:]
    expected=[l.strip() for c in codes for l in c['text'].splitlines() if l.strip()]
    actual=[l[1] for l in lines]
    check(path.name+' full printable native code sequence (internal spaces retained)',actual==expected,{'expected_lines':len(expected),'actual_lines':len(actual),'first_mismatch':next(((i,a,b) for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),None)})
    # Check per-block indentation from glyph positions, ignoring only PDF-extraction-leading spaces.
    offset=0
    for c in codes:
        source_lines=[l for l in c['text'].splitlines() if l.strip()]
        observed=lines[offset:offset+len(source_lines)];offset+=len(source_lines)
        first=observed[0][2] if observed else 0
        char_width=code_size*.60205
        errors=[]
        for raw,got in zip(source_lines,observed):
            required=len(raw)-len(raw.lstrip()); measured=round((got[2]-first)/char_width)
            # Some text extractors insert a preceding space span on numbered code: measure first
            # actual printable glyph rather than the first space span in a follow-up raw check.
            if measured!=required:errors.append((raw,required,measured))
        check(path.name+' indentation '+c['id'],not errors,errors[:2])
    check(path.name+' no replacement glyph', '\ufffd' not in text)
    check(path.name+' selectable native mathematical and option text',all(s in text for s in ['stationary point','convex','random number generator','gradient_descent_OLS']))
    # Clean strips optional provenance, never essential authority or corrections.
    if 'clean' in path.name.lower():
        check(path.name+' optional provenance removed','Source: source/tutorials' not in text and 'Title metadata:' not in text)
        check(path.name+' essential caveats retained',all(s in text for s in ['impossible as written','not an official poll key','Independent correction']))
    log=path.with_suffix('.log')
    if log.exists():
        lt=log.read_text(errors='replace')
        check(path.name+' no overfull boxes or missing glyphs','Overfull \\hbox' not in lt and 'Overfull \\vbox' not in lt and 'Missing character:' not in lt)
    locations={p['id']:[i+1 for i,page in enumerate(doc) if p['heading'] in page.get_text().replace('\n',' ')] for p in pairs}
    report_pdfs.append(dict(path=str(path),physical_pages=len(doc),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),question_locations=locations,visual_review='See visual-review.json; final integrated editions remain parent responsibility'))
    doc.close()
ind=load('independent-checks.json')
check('independent mathematics 226 passing checks',ind['status']=='passed' and ind['check_count']==226 and all(x['passed'] for x in ind['checks']))
result=dict(status='passed' if all(c['passed'] for c in checks) else 'failed',check_count=len(checks),passed=sum(c['passed'] for c in checks),failed=[c for c in checks if not c['passed']],checks=checks,pdfs=report_pdfs,independent_check_count=ind['check_count'],supplied_code_executed=False,limitations=['Original .tex/.py bytes unavailable; printable PDF transcription, not recovered source bytes.','Classroom image-only code/options compared visually; mathematical API semantics are independently explained, not an official key.','Standalone validation is not final integrated-PDF verification.'])
(T/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:result[k] for k in ['status','check_count','passed','failed']},indent=2,ensure_ascii=False))
raise SystemExit(0 if result['status']=='passed' else 1)
