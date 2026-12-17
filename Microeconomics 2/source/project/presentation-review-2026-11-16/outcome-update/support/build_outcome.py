"""Append seven new evidence-led slides; preserve every existing slide body."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json,subprocess,os,html,re
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent.parent
D=json.loads((HERE/'support/slides.json').read_text());BASE=ROOT/D['base'];OUT=ROOT/'Group Work'/D['output_name']
p=Presentation(BASE);original=list(p.slides);old_ids=list(p.slides._sldIdLst)
ledger=json.loads((HERE/'support/sources-ledger.json').read_text());sources={s['id']:s for s in ledger['sources']}
BG='FFFFFF';NAVY='14213D';TEAL='137C79';MUTED='596575';PALE='E5F2EF';RULE='D9DFE7';RED='AB4C3B'
snap={'base':str(BASE),'sha256':sha256(BASE.read_bytes()).hexdigest(),'slides':len(original),'source_shapes':{str(s.slide_id):sha256(s._element.xml.encode()).hexdigest() for s in original}}
(HERE/'support/input-snapshot.json').write_text(json.dumps(snap,indent=2))

def text(s,value,x,y,w,h,size=24,bold=False,color=NAVY,serif=False):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(.01);tf.margin_top=tf.margin_bottom=Inches(.01)
    for i,ln in enumerate(value.split('\n')):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.text=ln;pa.font.name='Liberation Serif' if serif else 'Liberation Sans';pa.font.size=Pt(size);pa.font.bold=bold;pa.font.color.rgb=RGBColor.from_string(color);pa.space_after=Pt(0);pa.line_spacing=1.1
    return sh

def rect(s,x,y,w,h,c):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(c);sh.line.fill.background();return sh

def base(d):
    s=p.slides.add_slide(p.slide_layouts[0])
    for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
    s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(BG)
    text(s,'MICROECONOMICS 2 · TEAM A6',.65,.28,10,.3,12,True,MUTED)
    text(s,d['title'],.65,.86,12.0,.9,30,False,NAVY,True)
    rect(s,.67,1.85,12,.016,RULE);rect(s,.67,6.93,12,.016,RULE)
    text(s,'Sources: '+', '.join(f'[{n}]' for n in d['sources'])+' · full evidence and limits in notes',.7,7.05,9.7,.24,10,False,MUTED)
    text(s,d['speaker']+' · '+d['id'],10.6,7.05,2.1,.24,10,False,MUTED)
    return s

def takeaway(s,value):
    rect(s,.7,6.13,11.94,.59,PALE);text(s,value,.87,6.23,11.56,.4,20,True,TEAL)
new=[]
for d in D['slides']:
    s=base(d);v=d['visible'];kind=d['kind']
    if kind=='mechanism':
        text(s,v[0],.85,2.08,11.6,.6,25,True,TEAL)
        text(s,v[1],.85,2.85,11.6,.65,24)
        for j,ln in enumerate(v[2:6]):
            text(s,str(j+1),.88,3.67+j*.53,.4,.4,22,True,TEAL);text(s,ln,1.45,3.67+j*.53,10.9,.45,23)
        takeaway(s,v[6])
    elif kind=='chart':
        f=ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png';s.shapes.add_picture(str(f),Inches(.75),Inches(1.99),width=Inches(6.0))
        text(s,v[0],7.65,2.1,4.7,.9,25,True,TEAL)
        for j,ln in enumerate(v[1:5]):text(s,ln,7.65,3.15+j*.66,4.7,.6,20)
        takeaway(s,v[5]);text(s,'Chapter and retrospective authors worked for AT&T; comparison evidence is descriptive.',.85,6.77,11.5,.2,10,False,MUTED)
    elif kind=='consumer':
        for x,items,c in [(.85,v[:3],RED),(7.0,v[3:6],TEAL)]:
            text(s,items[0],x,2.15,5.4,.55,25,True,c)
            text(s,items[1],x,3.0,5.4,1.0,30,True)
            text(s,items[2],x,4.25,5.35,1.5,24)
        takeaway(s,v[6])
    elif kind=='court':
        for j in range(2):
            y=2.16+j*1.55;text(s,v[j*2],.85,y,3.35,1.05,25,True,TEAL);text(s,v[j*2+1],4.5,y,7.9,1.1,24)
        text(s,v[4],.85,5.49,11.5,.4,22,False,MUTED);takeaway(s,v[5])
    elif kind=='efficiency':
        for x,items in [(.85,v[:3]),(7.0,v[3:6])]:
            text(s,items[0],x,2.1,5.3,.82,43,True,TEAL)
            text(s,items[1],x,3.05,5.25,.8,25,True)
            text(s,items[2],x,4.12,5.25,1.15,23)
        text(s,v[6],.85,5.5,11.5,.4,24,True);takeaway(s,v[7])
    elif kind=='investment':
        text(s,v[0],.85,2.1,11.5,.45,24,True,TEAL)
        for j,ln in enumerate(v[1:3]):text(s,ln,.85,2.95+j*.63,11.5,.53,29,True)
        text(s,v[3],.85,4.29,11.5,.4,20,False,MUTED)
        text(s,v[4],.85,5.02,11.5,.45,26,True)
        text(s,v[5],.85,5.56,11.5,.4,22)
        takeaway(s,v[6])
    elif kind=='conclusion':
        text(s,v[0],.85,2.1,11.5,.82,29,True,TEAL)
        text(s,v[1],.85,3.16,11.5,.8,24)
        text(s,v[2],.85,4.27,11.5,.83,23)
        text(s,v[3],.85,5.36,11.5,.6,22)
        takeaway(s,v[4])
    notes=[f"NEW PROPOSED SCRIPT — {d['speaker']} — {d['seconds']} seconds",d['script'],'VISIBLE COPY',*v,'COURSE CONNECTION',d['lecture'],'SOURCE AND INFERENCE BOUNDARIES']
    for n in d['sources']:notes.append(f'[{n}] {sources[n]["title"]}\n{sources[n]["url"]}')
    notes+=['Exact passages: outcome-update/support/exact-evidence.json. Current slide-claim provenance: outcome-update/NEW-SLIDES.md. Study-level source checks do not reproduce confidential models or identify consumer welfare. The protected package differs from unprotected ownership. Historical seven-year right is not asserted to operate today. Proposed timings are not measured rehearsal.']
    s.notes_slide.notes_text_frame.text='\n\n'.join(notes);new.append(s)
# Preserve all59 original slides; superseded visible tail becomes hidden, other sections untouched.
for s in original[13:20]:s._element.set('show','0')
by_part={s.part:e for s,e in zip(list(p.slides),list(p.slides._sldIdLst))}
order=original[:13]+new+original[13:]
for e in list(p.slides._sldIdLst):p.slides._sldIdLst.remove(e)
for s in order:p.slides._sldIdLst.append(by_part[s.part])
p.save(OUT)
new_ids={s.slide_id for s in new};rows=[]
for i,s in enumerate(p.slides,1):
    ident=next((d['id'] for d,ns in zip(D['slides'],new) if ns.slide_id==s.slide_id),f'RETAINED-{s.slide_id}')
    rows.append({'physical':i,'id':ident,'slide_id':s.slide_id,'hidden':s._element.get('show')=='0','new':s.slide_id in new_ids})
manifest={'output':str(OUT),'base':str(BASE),'visible':20,'hidden':46,'total':66,'new':7,'originals_retained':59,'timing_seconds':855,'not_measured_rehearsal':True,'manifest':rows}
(HERE/'support/build-manifest.json').write_text(json.dumps(manifest,indent=2))
# New-slides-only preview, created by removing relationships only in a separate package.
q=Presentation(OUT)
for idx in reversed(range(len(q.slides))):
    if not 13<=idx<20:
        el=q.slides._sldIdLst[idx];q.part.drop_rel(el.rId);q.slides._sldIdLst.remove(el)
q.save(HERE/'New Siheon and Matteo Slides.pptx')
# Readable provenance report and HTML follow the same spec, not a stale prior handoff.
lines=['# New Siheon and Matteo slides — outcome update','',f'Base: `{BASE}`. Output: `{OUT}`.','', 'Seven newly authored slides replace only the visible Siheon/Matteo sections. The preceding 13 visible slides remain unchanged. All 59 existing slides are retained; the seven superseded ending slides are now hidden. 20 visible + 46 hidden = 66 total. Siheon and Matteo retain 165 seconds each. Whole-talk planned budget remains 14:15 including handovers; not a measured rehearsal.','', '## Evidence and judgment','', 'The court outcome, a proposed group preference for protected clearance, and observed downstream economic changes are different propositions. The new slides make the positive argument explicit without claiming that mixed descriptive outcomes identify a net consumer benefit. DIRECTV Now, HBO Max, affiliate-revenue indices and average simulated pay-TV bills remain different products/measures.','', '## Research scope','', 'Four source bodies were retrieved live: AT&T 2019 and 2021 annual reports, Variety March 2019 price reporting, and the completed 2022 separation release. The legal mirror and a pressroom route returned HTTP403; the official opinion and public HBO release use retained, provenance-labelled primary captures. Existing chapter/retrospective evidence is reused. No new causal study or confidential-model replication is claimed. New web search was bounded to seven targeted queries, plus these six fetch attempts; no claim of literature exhaustion. A dedicated token/cost breakdown for this mixed build/research turn is unavailable; no billing figures are fabricated.','']
for i,d in enumerate(D['slides'],14):
    lines += [f"## {d['id']} — physical {i} — {d['speaker']} — {d['seconds']} seconds",'',d['title'],'','### On-slide content','']
    lines += [ln+'['+']['.join(map(str,d['sources']))+']' for ln in d['visible']]
    lines+=['','### Exact proposed speech','',d['script'],'','### Course connection','',d['lecture'],'','### What this supports and does not support','', {'mechanism':'Input criticism weakens the point prediction; no replacement weight, departure rate or monthly contribution is certified true.','chart':'Descriptive protected-transaction evidence is consistent with limited/constrained leverage; it does not isolate ownership, arbitration or consumer welfare.','consumer':'Product access and a reported retail price increase are real events. They are not the same outcome measure, a representative bill panel, or causal effects of the merger.','court':'The injunction result concerns the evidential showing; no proven-harm-versus-consumer-savings balancing result is attributed to the court.','efficiency':'$352m is modelled annual firm savings; $700m is management-reported synergies on a different basis. Do not add them or assume consumer pass-through.','investment':'Same-filing segment costs/income are comparable within that report; spending is not quality, and commercial disappointment is not consumer harm.','conclusion':'This is a conditional economic policy judgment by the group, not a newly estimated effect or a historical court finding.'}[d['kind']],'']
lines+=['## Sources','']
(HERE/'NEW-SLIDES.md').write_text('\n'.join(lines))
helper='/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
subprocess.run(['python3',helper,'--ledger',str(HERE/'support/sources-ledger.json'),'render','--replace-in',str(HERE/'NEW-SLIDES.md')],check=True)
# Exact source inventory and untouched body verification can be rerun independently.
print(json.dumps(manifest,indent=2))
