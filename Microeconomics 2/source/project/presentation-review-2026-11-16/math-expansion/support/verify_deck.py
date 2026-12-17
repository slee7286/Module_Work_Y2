"""Verify math-expanded slide flags, actual geometry, text export and source preservation."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json,re,subprocess,zipfile
from pptx import Presentation
from pptx.util import Inches
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';OUT=HERE/'render'
m=json.loads((SUP/'build-manifest.json').read_text());a=json.loads((SUP/'input-audit.json').read_text());spec=json.loads((SUP/'show-spec.json').read_text())['slides']
p=Presentation(m['output']);b=Presentation(m['base']);oldmap={s.slide_id:s for s in b.slides};newmap={s.slide_id:s for s in p.slides};checks=[]
def ck(name,ok,details=None):checks.append({'check':name,'pass':bool(ok),'details':details})
def strings(slide):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text.strip():yield sh.text
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    if cell.text.strip():yield cell.text
NAME=re.compile(r'\b(?:Joel|Jack|Ethan|Siheon|Matteo)\b')
ID=re.compile(r'\b(?:[TBMSR]\d{2}|EQ-(?:EDM|RETAIL|FEE))\b')
ck('Both input decks unchanged',all(sha256(Path(a[k]['path']).read_bytes()).hexdigest()==a[k]['sha256'] for k in ['current','reconciled']))
ck('69total /25visible /44hidden',len(p.slides)==69 and sum(s._element.get('show')!='0' for s in p.slides)==25)
ck('Every manifest slide has a nonempty title',len(m['manifest'])==69 and all(isinstance(r['title'],str) and r['title'].strip() for r in m['manifest']))
ck('All66 prior slides retained once',all(sum(s.slide_id==old.slide_id for s in p.slides)==1 for old in b.slides))
ck('First25 are actual visible show; remainder hidden',all((s._element.get('show')=='0')==(i>=25) for i,s in enumerate(p.slides)))
ck('Only two previously hidden slides restored',[s.slide_id for s in p.slides if s.slide_id in oldmap and oldmap[s.slide_id]._element.get('show')=='0' and s._element.get('show')!='0']==[291,296])
ck('All previously visible20 remain visible',all(newmap[s.slide_id]._element.get('show')!='0' for s in b.slides if s._element.get('show')!='0'))
ck('Exactly five net visible additions',sum(s._element.get('show')!='0' for s in p.slides)-sum(s._element.get('show')!='0' for s in b.slides)==5)
def bodyxml(s):
    el=deepcopy(s._element);el.attrib.pop('show',None);return str(el.xml)
ck('All64 non-restored original slide bodies unchanged',all(bodyxml(s)==bodyxml(newmap[s.slide_id]) for s in b.slides if s.slide_id not in [291,296]))
ck('All previous notes preserved verbatim',all(newmap[s.slide_id].notes_slide.notes_text_frame.text.endswith(s.notes_slide.notes_text_frame.text) for s in b.slides))
ck('All25 current scripts read back exactly',all(d['script'] in p.slides[i].notes_slide.notes_text_frame.text and f"Target: {d['seconds']} seconds" in p.slides[i].notes_slide.notes_text_frame.text for i,d in enumerate(spec)))
ck('No presenter names or internal IDs on slides',all(not NAME.search(t) and not ID.search(t) for s in p.slides for t in strings(s)))
ck('Current speaker/internal reference stays in visible-slide notes',all('Presenter: '+d['speaker'] in p.slides[i].notes_slide.notes_text_frame.text and 'Internal slide reference: '+d['key'] in p.slides[i].notes_slide.notes_text_frame.text for i,d in enumerate(spec)))
ck('Math receipt passes all17 checks',json.loads((SUP/'math-checks.json').read_text())['status']=='PASS')
ck('Unrehearsed14:15 budget, with20s handovers',sum(d['seconds'] for d in spec)+20==855)
for filename,expected in [('all-slides.pdf',69),(Path(m['output']).stem+'.pdf',25),('Five Added Math Slides.pdf',5)]:
    data=subprocess.check_output(['pdfinfo',str(OUT/filename)],text=True);match=re.search(r'Pages:\s+(\d+)',data);ck(filename+' page count',match is not None and int(match.group(1))==expected)
raw=subprocess.check_output(['pdftotext','-raw',str(OUT/'all-slides.pdf'),'-'],text=True).split('\f')
# LibreOffice exports fallback-font implication arrows at the end of a text run.
# Compare the remaining characters in order, and count those arrows independently.
def norm(t):return re.sub(r'\s+','',t).replace('ﬁ','fi').replace('ﬂ','fl').replace('•','').replace('\u00ad','').replace('⇒','')
missing=[]
for i,s in enumerate(p.slides):
    for t in strings(s):
        if norm(t) not in norm(raw[i]):missing.append({'physical':i+1,'text':t})
ck('All native text/equations/table cells exported',not missing,missing)
ck('Every implication arrow survives export',all(sum(t.count('⇒') for t in strings(s))==raw[i].count('⇒') for i,s in enumerate(p.slides)))
ck('No names or internal IDs in PDF',all(not NAME.search(t) and not ID.search(t) for t in raw))
# Check actual native frames for the five new/promoted slides; tables use their full row-height sum.
collisions=[];bounds=[];added=[r for r in m['manifest'] if r['new'] or r['restored']]
for r in added:
    s=p.slides[r['physical']-1];items=[]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text.strip() or sh.has_table:
            h=sum(row.height for row in sh.table.rows) if sh.has_table else sh.height
            box=(sh.left,sh.top,sh.left+sh.width,sh.top+h)
            items.append((sh.shape_id,box))
            if box[0]<0 or box[1]<0 or box[2]>p.slide_width or box[3]>p.slide_height:bounds.append((r['physical'],sh.shape_id))
    for (i,x),(j,y) in combinations(items,2):
        if min(x[2],y[2])-max(x[0],y[0])>Inches(.015) and min(x[3],y[3])-max(x[1],y[1])>Inches(.015):collisions.append((r['physical'],i,j))
ck('No intersecting text/table frames on the five additions',not collisions,collisions)
ck('All added text/table frames within canvas',not bounds,bounds)
ck('PPTX ZIP integrity',zipfile.ZipFile(m['output']).testzip() is None)
ck('Original source chart bytes unchanged',all([sha256(sh.image.blob).hexdigest() for sh in s.shapes if sh.shape_type==13]==[sha256(sh.image.blob).hexdigest() for sh in newmap[s.slide_id].shapes if sh.shape_type==13] for s in b.slides))
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),'failed':[c for c in checks if not c['pass']],'details':checks,'scope':'Exact mathematical checks, flags, source preservation, actual notes, native-frame geometry and complete PDF text. Visual review and offline preview checks are recorded separately. Not measured rehearsal or native PowerPoint-machine verification.'}
(SUP/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2))
if result['failed']:raise SystemExit(1)
