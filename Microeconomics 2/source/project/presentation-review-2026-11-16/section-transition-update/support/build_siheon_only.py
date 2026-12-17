"""Add exactly one opening slide to Siheon-Final; preserve all six existing slides."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import json,zipfile,re,subprocess,os
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';PROJECT=HERE.parent.parent
SOURCE=PROJECT/'Siheon-Final.pptx';OUTPUT=HERE/'Siheon - With Uncertainty Bridge.pptx';RENDER=HERE/'siheon-render'
RENDER.mkdir(exist_ok=True)
p=Presentation(SOURCE);prior=list(p.slides)
assert len(prior)==6,'Expected the supplied six-slide Siheon deck.'
source_hash=sha256(SOURCE.read_bytes()).hexdigest()
INK='14213D';TEAL='137C79';MUTED='596575';PALE='E5F2EF';RULE='D9DFE7'
def text(s,value,x,y,w,h,size=22,bold=False,color=INK,serif=False):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(.015);tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(value.split('\n')):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.text=line;pa.font.name='Liberation Serif' if serif else 'Liberation Sans';pa.font.size=Pt(size);pa.font.bold=bold;pa.font.color.rgb=RGBColor.from_string(color);pa.space_before=pa.space_after=Pt(0);pa.line_spacing=1.05
    return sh

def rect(s,x,y,w,h,color):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color);sh.line.fill.background()

s=p.slides.add_slide(p.slide_layouts[0])
for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor(255,255,255)
text(s,'AT&T / TIME WARNER',.7,.34,11.93,.24,11,color=MUTED)
text(s,'Useful mechanisms—not precise predictions',.7,.87,11.93,.86,30,serif=True)
rect(s,.7,1.79,11.93,.012,RULE)
text(s,'The models so far',.88,2.02,5.55,.36,21,True,TEAL)
text(s,'Explain incentives using illustrative payoffs;\nthey do not calibrate the actual merger effect.',.88,2.47,5.55,.74,19)
text(s,'DOJ and AT&T estimates',6.95,2.02,5.55,.36,21,True,TEAL)
text(s,'Depend on disputed inputs—not observed\nwholesale or retail effects.',6.95,2.47,5.55,.74,19)
text(s,'Δw = (1 − α) × m × L × d',.88,3.47,11.4,.61,33,serif=True)
text(s,'Bargaining weight · contribution · departures · DIRECTV diversion',.88,4.17,11.4,.39,19,color=MUTED)
text(s,'Input uncertainty can compound into a wide range of fee predictions.',.88,4.85,11.4,.72,23)
text(s,'No uncertainty interval is estimated here; uncertainty does not prove every estimate wrong.',.88,5.57,11.4,.36,15,color=MUTED)
rect(s,.7,6.10,11.93,.70,PALE)
text(s,'Check the inputs, show the sensitivity, then compare the predictions with evidence.',.87,6.16,11.59,.54,20,True,TEAL)
rect(s,.7,6.94,11.93,.012,RULE)
text(s,'Δw is the wholesale increment, not the net retail bill effect. Definitions and sources in notes.',.7,7.04,11.93,.23,11,color=MUTED)
s.notes_slide.notes_text_frame.text='''Presenter: Siheon
Current physical position: 1 of 7
Purpose: Handover immediately after Ethan; original six Siheon-Final slides follow unchanged.

SUGGESTED HANDOVER / OPENING
The models Joel, Jack and Ethan have shown explain possible mechanisms, not accurate case-specific point predictions. The DOJ and AT&T calculations also depend on disputed inputs. In this expression the bargaining term, contribution, departures and diversion multiply, so uncertainty can compound. That does not prove either forecast wrong or give us a measured variance. Before drawing conclusions, we need to audit the inputs, show sensitivity, and compare predictions with evidence.

SOURCE AND CLAIM BOUNDARIES
Retained Chapter 5 IV.C–V and its technical appendix; supplied Siheon-Final slides 1–3 and Ethan input-comparison and forecast slides. These are already retained project sources; no external research added. The earlier models remain useful, internally valid illustrations under their assumptions, not empirically calibrated estimates of this merger. Neither expert point forecast is established as accurate merely by solving its model. Uncertainty does not prove every model false. No input distributions, covariance matrix, measured variance or confidence interval has been estimated here; “huge variance” is not presented as a measured statistical result. Δw denotes the wholesale increment, not the net retail bill forecast. L retains the source-specific departure/loss construction and its horizon must match contribution m. The full joint defence worksheet is not available in retained sources.
'''
# Move only the new slide; never edit the existing slides or their notes.
el=p.slides._sldIdLst[-1];p.slides._sldIdLst.remove(el);p.slides._sldIdLst.insert(0,el)
p.core_properties.title='Siheon — original six slides plus uncertainty opening'
p.save(OUTPUT)
q=Presentation(OUTPUT)
def notes(x):return x.notes_slide.notes_text_frame.text if x.has_notes_slide else ''
def body(x):return str(x._element.xml)
checks=[]
def ck(label,ok):checks.append({'check':label,'pass':bool(ok)})
ck('Exactly seven slides',len(q.slides)==7)
ck('All seven visible',all(x._element.get('show')!='0' for x in q.slides))
ck('Original six body XML and order unchanged',all(body(a)==body(b) for a,b in zip(prior,list(q.slides)[1:])))
ck('Original six notes unchanged',all(notes(a)==notes(b) for a,b in zip(prior,list(q.slides)[1:])))
ck('Original six stable slide identities unchanged',[a.slide_id for a in prior]==[b.slide_id for b in list(q.slides)[1:]])
ck('Original input file unchanged',sha256(SOURCE.read_bytes()).hexdigest()==source_hash)
ck('New opening contains fee equation',any(sh.has_text_frame and sh.text=='Δw = (1 − α) × m × L × d' for sh in q.slides[0].shapes))
ck('PPTX ZIP integrity',zipfile.ZipFile(OUTPUT).testzip() is None)
# The earlier broad build is outside the corrected scope. Remove only our own
# generated combined output, and only if it still exactly matches our saved audit.
unrequested=PROJECT/'Group Work/A6 Comprehensive Development Deck - Speaker Transitions.pptx'
audit=SUP/'all-slides.pptx';removed=False
if unrequested.exists() and audit.exists():
    a=Presentation(unrequested);b=Presentation(audit)
    def without_visibility(slide):
        el=deepcopy(slide._element);el.attrib.pop('show',None);return str(el.xml)
    same=len(a.slides)==len(b.slides) and all(without_visibility(x)==without_visibility(y) and notes(x)==notes(y) for x,y in zip(a.slides,b.slides))
    if not same:raise RuntimeError('Generated combined deck changed since our build; refusing to delete it.')
    unrequested.unlink();removed=True
ck('Unrequested generated combined deck absent',not unrequested.exists())
# Verify all three user input files against their immutable pre-edit inventory.
inv=json.loads((SUP/'input-inventory.json').read_text())
ck('Ethan, main and Siheon source files all untouched',all(sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256'] for v in inv.values()))
result={'scope':'Siheon only: one opening slide plus the six original slides, unmodified.','output':str(OUTPUT),'source':str(SOURCE),'source_sha256':source_hash,'total':len(q.slides),'removed_unrequested_generated_combined_deck':removed,'checks':checks}
(SUP/'siheon-only-manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
if not all(x['pass'] for x in checks):raise RuntimeError(json.dumps(result,indent=2))
# Render the actual seven-slide deliverable, not an approximation.
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-v',f'{HERE}:/input:ro','-v',f'{RENDER}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/input/'+OUTPUT.name]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=180);(SUP/'siheon-render.log').write_text(r.stdout+r.stderr);r.check_returncode()
pdf=RENDER/(OUTPUT.stem+'.pdf');info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
ck('PDF has seven pages',re.search(r'Pages:\s+7\b',info) is not None)
subprocess.run(['pdftoppm','-scale-to','1800','-png',str(pdf),str(RENDER/'slide')],check=True,timeout=120)
imgs=sorted(RENDER.glob('slide-*.png'),key=lambda x:int(x.stem.split('-')[-1]));ck('All seven slides rendered',len(imgs)==7)
for offset in range(0,len(imgs),4):
    sheet=Image.new('RGB',(1920,1160),'#e7ebeb');draw=ImageDraw.Draw(sheet)
    for i,path in enumerate(imgs[offset:offset+4]):
        im=Image.open(path);im.thumbnail((945,535));x=i%2*960;y=i//2*580;sheet.paste(im,(x,y+30));draw.text((x+12,y+8),f'Slide {offset+i+1}',fill='black')
    sheet.save(RENDER/f'contact-{offset//4+1}.png')
raw=subprocess.check_output(['pdftotext','-raw',str(pdf),'-'],text=True).split('\f')
def strings(x):
    for sh in x.shapes:
        if sh.has_text_frame and sh.text.strip():yield sh.text
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    if cell.text.strip():yield cell.text
# Poppler may move implication arrows within a mathematical run; compare their
# count separately rather than accepting missing mathematical symbols.
def norm(x):return re.sub(r'\s+','',x).replace('ﬁ','fi').replace('ﬂ','fl').replace('•','').replace('\u00ad','').replace('⇒','')
missing=[{'slide':i+1,'text':t} for i,x in enumerate(q.slides) for t in strings(x) if norm(t) not in norm(raw[i])]
ck('Every native text and table cell exported',not missing)
ck('All implication arrows exported',all(sum(t.count('⇒') for t in strings(x))==raw[i].count('⇒') for i,x in enumerate(q.slides)))
result.update({'pdf':str(pdf),'checks':checks,'missing_text':missing,'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','verification_scope':'Exact original-six preservation and seven-page actual LibreOffice rendering. Visual review recorded separately; not native PowerPoint playback.'})
(SUP/'siheon-only-manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in result.items() if k not in ['checks','source_sha256']},indent=2,ensure_ascii=False));print('Checks:',len(checks))
if result['status']!='PASS':raise SystemExit(1)
