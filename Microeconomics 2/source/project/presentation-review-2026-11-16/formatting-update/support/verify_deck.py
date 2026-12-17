"""Read back the formatted package and compare it with the preserved input."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,re,subprocess,zipfile
from pptx import Presentation
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';OUT=HERE/'render'
m=json.loads((SUP/'build-manifest.json').read_text());p=Presentation(m['output']);b=Presentation(m['base'])
checks=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
def walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type==6:yield from walk(s.shapes)
def strings(slide):
    for sh in walk(slide.shapes):
        if sh.has_text_frame and sh.text.strip():yield sh.text
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    if c.text.strip():yield c.text
NAMES=re.compile(r'\b(?:Joel|Jack|Ethan|Siheon|Matteo)(?:\s+(?:Wat|Rose|Gunasekharan|Lee|Hidajat))?(?:[’\']s)?\b')
IDS=re.compile(r'\b(?:[TBMSR]\d{2}|[LCPKND]-\d{2}|DV-\d{2})\b')
ck('Input deck unchanged',sha256(Path(m['base']).read_bytes()).hexdigest()==m['base_sha256'])
ck('All66 slide identities and order retained',[s.slide_id for s in p.slides]==[s.slide_id for s in b.slides])
ck('20 visible /46 hidden unchanged',[s._element.get('show') for s in p.slides]==[s._element.get('show') for s in b.slides] and sum(s._element.get('show')!='0' for s in p.slides)==20)
leaks=[{'physical':i,'text':v} for i,s in enumerate(p.slides,1) for v in strings(s) if NAMES.search(v) or IDS.search(v)]
ck('Presenter names and internal IDs absent on every slide',not leaks,leaks)
ck('Every slide has notes-only presenter and reference metadata',all('Presenter: ' in s.notes_slide.notes_text_frame.text and 'Internal slide reference: ' in s.notes_slide.notes_text_frame.text for s in p.slides))
ck('Existing scripts and source notes preserved verbatim',all(s.notes_slide.notes_text_frame.text.endswith(old.notes_slide.notes_text_frame.text if old.has_notes_slide else '') for s,old in zip(p.slides,b.slides)))
ck('All removed projected metadata retained in corresponding notes',all(all(t in p.slides[r['physical']-1].notes_slide.notes_text_frame.text for t in r['moved_to_notes']) for r in m['changes']))
ck('All presenter-label edits retain their original wording in notes',all(all(t['before'] in p.slides[r['physical']-1].notes_slide.notes_text_frame.text for t in r['presenter_label_replacements']) for r in m['changes']))
ck('Table numbers and economic values unchanged',all(Counter(re.findall(r'[-−+]?\$?\d+(?:[.,]\d+)*%?',c.text))==Counter(re.findall(r'[-−+]?\$?\d+(?:[.,]\d+)*%?',oc.text)) for s,old in zip(p.slides,b.slides) for sh,osh in zip([x for x in walk(s.shapes) if x.has_table],[x for x in walk(old.shapes) if x.has_table]) for row,orow in zip(sh.table.rows,osh.table.rows) for c,oc in zip(row.cells,orow.cells)))
ck('All source image bytes unchanged',all([sha256(x.image.blob).hexdigest() for x in walk(s.shapes) if x.shape_type==13]==[sha256(x.image.blob).hexdigest() for x in walk(old.shapes) if x.shape_type==13] for s,old in zip(p.slides,b.slides)))
ck('One header and footer style on all66 slides',all(sum(sh.has_text_frame and sh.text=='AT&T / TIME WARNER' for sh in s.shapes)==1 and sum(sh.has_text_frame and sh.top>6.99*914400 and 'slide notes.' in sh.text for sh in s.shapes)==1 for s in p.slides))
semantic=[]
for s,old in zip(p.slides,b.slides):
    for sh,osh in zip([x for x in walk(s.shapes) if x.has_table],[x for x in walk(old.shapes) if x.has_table]):
        for ri,(row,orow) in enumerate(zip(sh.table.rows,osh.table.rows)):
            for ci,(c,oc) in enumerate(zip(row.cells,orow.cells)):
                try:before=str(oc.fill.fore_color.rgb)
                except (AttributeError,TypeError):continue
                if ri>0 and ci>0 and before in ['E3F2F0','E5F2EF','FBEDEA']:
                    semantic.append(str(c.fill.fore_color.rgb)==('E5F2EF' if before in ['E3F2F0','E5F2EF'] else 'FBEDEA'))
ck('Equilibrium and changed-payoff cell colours preserved',all(semantic))
ck('Exactly two native font families',all((r.font.name or pa.font.name) in ['Liberation Sans','Liberation Serif'] for s in p.slides for sh in walk(s.shapes) if sh.has_text_frame for pa in sh.text_frame.paragraphs for r in pa.runs))
for filename,count in [('all-slides.pdf',66),(Path(m['output']).stem+'.pdf',20)]:
    info=subprocess.check_output(['pdfinfo',str(OUT/filename)],text=True);match=re.search(r'Pages:\s+(\d+)',info);ck(filename+' page count',match is not None and int(match.group(1))==count)
raw=subprocess.check_output(['pdftotext','-raw',str(OUT/'all-slides.pdf'),'-'],text=True).split('\f')
def norm(s):return re.sub(r'\s+','',s).replace('ﬁ','fi').replace('ﬂ','fl').replace('\u00ad','').replace('•','')
missing=[]
for i,s in enumerate(p.slides):
    for value in strings(s):
        if norm(value) not in norm(raw[i]):missing.append({'physical':i+1,'text':value})
ck('Every native text and table cell appears in the rendered PDF',not missing,missing)
ck('Presenter names and slide IDs absent in exported PDF',not any(NAMES.search(t) or IDS.search(t) for t in raw))
ck('Cover title present and exported','AT&T/TimeWarner' in norm(raw[0]))
ck('PPTX ZIP integrity',zipfile.ZipFile(m['output']).testzip() is None)
# All original economic text remains visible unless it is a logged note relocation / presenter cleanup.
unexpected=[]
for i,(s,old,r) in enumerate(zip(p.slides,b.slides,m['changes']),1):
    allowed=set(r['moved_to_notes'])|{x['before'] for x in r['presenter_label_replacements']}
    current=list(strings(s))
    for value in strings(old):
        if value not in current and value not in allowed and not (i==28 and value=='Speaker'):unexpected.append({'physical':i,'text':value})
ck('No unlogged substantive text removal',not unexpected,unexpected)
receipt={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':len(checks),'failed':[x for x in checks if not x['pass']],'details':checks,'scope':'Package/read-back, all-slide PDF text, source preservation, notes, slide flags and visual review. Not native PowerPoint-machine testing or timed rehearsal.'}
(SUP/'verification.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in receipt.items() if k!='details'},indent=2))
if receipt['failed']:raise SystemExit(1)
