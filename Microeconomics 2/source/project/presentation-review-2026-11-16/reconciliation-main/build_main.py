"""Reconcile in the user's Main package; preserve its native layouts and all 55 slides."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import re
import subprocess
from copy import deepcopy
from PIL import Image
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
SPEC=json.loads((HERE/'main-blueprint.json').read_text())
INPUTS=json.loads((HERE/'inputs.json').read_text())
SOURCES={s['id']:s for s in json.loads((HERE.parent/'support/sources-ledger.json').read_text())['sources']}
source=Path(INPUTS['main']['path']);prs=Presentation(source)
original=list(prs.slides);original_ids=list(prs.slides._sldIdLst)
OUT=ROOT/'Group Work'/SPEC['output_name']
BG='FFFFFF';NAVY='14213D';TEAL='137C79';RED='AB4C3B';MUTED='596575';PALE='E5F2EF';LIGHT='EDF0F5';RULE='D9DFE7'
FONT='Liberation Sans';SERIF='Liberation Serif';fits=[]
# Reuse only inspected drawing helpers, never execute the previous deck builder.
prior=HERE.parent/'reconciliation-draft5/build_reconciled.py'
tree=ast.parse(prior.read_text())
helper_names={'clear','box','text','center','line','base','ribbon','card','table'}
module=ast.Module(body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) or isinstance(n,ast.FunctionDef) and n.name in helper_names],type_ignores=[])
exec(compile(module,str(prior),'exec'),globals())
# The imported module has no assignments or build actions.
for label,q in [('regular',FONT),('bold',FONT+':style=Bold')]:
    f=subprocess.check_output(['fc-match','-f','%{file}',q],text=True).strip();pdfmetrics.registerFont(TTFont(label,f))


def frames(slide):
    for s in slide.shapes:
        if s.has_text_frame:yield s.text_frame
        if s.has_table:
            for row in s.table.rows:
                for c in row.cells:yield c.text_frame


def replace_shape(shape,value,size=None):
    p=shape.text_frame.paragraphs[0]
    template=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    shape.text_frame.clear();p=shape.text_frame.paragraphs[0]
    run=p.add_run();run.text=value
    if template is not None:run._r.insert(0,template)
    run.font.name=FONT
    if size:run.font.size=Pt(size)
    p.space_before=p.space_after=Pt(0)


def exact(slide,old,new,size=None):
    matches=[s for s in slide.shapes if s.has_text_frame and s.text==old]
    if len(matches)!=1:raise ValueError(f'Expected one shape for {old!r}; found {len(matches)}')
    replace_shape(matches[0],new,size)
    return matches[0]


def title_shape(slide):
    choices=[s for s in slide.shapes if s.has_text_frame and .8<s.top/914400<1.2 and s.width>Inches(8)]
    return choices[0] if choices else None


def normalize(slide):
    for tf in frames(slide):
        for p in tf.paragraphs:
            for r in p.runs:r.text=r.text.replace('Why the forecast failed','Why the forecast was disputed')
    for el in slide._element.iter():
        if el.tag.endswith(('}latin','}ea','}cs')):
            el.set('typeface',SERIF if el.get('typeface')=='Georgia' else FONT)
    for tf in frames(slide):
        for p in tf.paragraphs:
            p.font.name=SERIF if p.font.name=='Georgia' else FONT
            for r in p.runs:r.font.name=SERIF if r.font.name=='Georgia' else FONT
    t=title_shape(slide)
    if t:
        t.height=Inches(.65)
        # Serif titles avoid the renderer's Georgia→monospace substitution.
        for p in t.text_frame.paragraphs:
            for r in p.runs:r.font.name=SERIF


def detailed_corrections(slide,number):
    # Repair the entire source deck including hidden development slides.
    for tf in frames(slide):
        for p in tf.paragraphs:
            for r in p.runs:
                r.text=r.text.replace('DOJ assumed 10% of leavers quit pay-TV; Carlton assumed about 20%. These are outside-option shares, not d itself.','10% / 20% are outside-option allocation assumptions, not observed blackout-leaver shares or DIRECTV diversion d.')
                r.text=r.text.replace('A customer who leaves a rival may choose DIRECTV, another pay-TV provider, or no pay-TV service. Carlton used a larger outside-option share (20% versus 10%), leaving fewer people available for recapture.','Leavers may choose DIRECTV, another provider or no pay-TV. The 10% / 20% outside-option assumptions are not observed blackout-leaver shares or DIRECTV diversion.')
    if number==22:
        exact(slide,'m   Recapture profit','Lifetime-value evidence',14)
        exact(slide,'Newer June 2017 margins and expected decline imply less profit per recaptured subscriber.','Customer lifetime values, not monthly margins. A documented conversion is required.',13)
        exact(slide,'d   DIRECTV diversion','Outside-option share\n(not d)',14)
        exact(slide,'More leavers quit pay-TV, so fewer switch to DIRECTV. These figures are cord-cutting shares, not d.','Allocation assumptions—not DIRECTV diversion or observed shares of blackout leavers.',13)
    if number==36:
        exact(slide,'DOJ used $1,324. Carlton cited the latest finalised June 2017 figure, $821; the chapter reports smaller, newer margins.','$1,324 / $821 are trial customer lifetime values—not monthly contribution. No direct substitution into Δw.',17)
    if number==38:
        exact(slide,'Margin m','Customer value and m')
        exact(slide,'Shapiro used $1,324, an average of older lifetime-value figures. Carlton cited the latest finalised June 2017 measure ($821) and observed falling margins. Each recaptured subscriber is worth less.','The trial compared lifetime values of $1,324 and $821. They are not monthly m. Lower forward-looking contribution can weaken recapture; conversion needs evidence.',16)
    if number==41:
        exact(slide,'Low, AA → (10, 90). Continued carriage changes both outside options.','Low, AA → (10,90), selected by acceptance on a tie. Assumed costless continuation; another SPE without selection.',16)
    if number==47:
        t=title_shape(slide)
        if t:replace_shape(t,'Archived comparison: earlier illustrative payoff grids',27)
    if number==44:
        exact(slide,'Distributors can and do use arbitration.','Arbitration is usable and enforceable; invocation need not occur.',15)
        exact(slide,'The payoffs in our tree are illustrative.','Coverage and continued carriage address the relevant leverage.',15)
        exact(slide,'What our view assumes','Remedy and welfare conditions',18)
    if number==43:
        exact(slide,'A blackout shows them that the threat is real (Lecture 4, reputation).','A dispute may affect later beliefs. Reputation needs a specified incentive and evidence.',16)
        exact(slide,'HBO and Dish. HBO was outside the offer. It was off Dish from November 2018 to July 2021.','HBO / DISH: uncovered programming; November 2018–July 2021 blackout. A scope warning—not a test of protected Turner arbitration.',16)
        exact(slide,'If time allows: more close substitutes mean fewer leavers reach DIRECTV and lower margins, so the illustrative blackout payoff of 20 shrinks. Below 10, Turner accepts the low offer again.','Alternatives outside DIRECTV can weaken recapture; repetition alone proves neither harm nor safety.',17)
    # Old spoken scripts use an incompatible numerical grid even where visible values are correct.
    notes=slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ''
    notes=notes.replace('At 55 Turner rejects','At 20 Turner rejects').replace('payoff drops to 45','payoff drops to 5').replace('which side of 50','which side of 10').replace('slides down from 55, and below 50','slides down from 20, and below 10')
    notes=notes.replace('Why the forecast failed','Why the forecast was disputed')
    if number==44:
        notes='BACKUP: Comparison evidence under protections is consistent with the favourable view, not an isolated arbitration effect. Distinguish usable rights, pass-through, merger-specific efficiencies, coverage and duration from the separate disclosure that profit points are illustrative. A threat-point option can matter without an actual hearing. Seven years is historical, not perpetual protection.'
    notes=notes.replace('10% and 20% represent the proportion of leavers quitting pay-TV rather than DIRECTV diversion.','10% and 20% are outside-option allocation assumptions, not observed proportions of blackout leavers or DIRECTV diversion.')
    slide.notes_slide.notes_text_frame.text=notes


for n,s in enumerate(original,1):normalize(s);detailed_corrections(s,n)

main=[];manifest=[]
for d in SPEC['main']:
    n=d['base_slide'];s=original[n-1] if n else prs.slides.add_slide(prs.slide_layouts[0])
    ident=d['id']
    if n:
        t=title_shape(s)
        if t and ident!='T01':replace_shape(t,d['title'],28);t.height=Inches(.65)
        # Update only the printed folio; retain original base composition and objects.
        for sh in s.shapes:
            if sh.has_text_frame and re.fullmatch(r'\d+\s*/\s*55',sh.text.strip()):replace_shape(sh,ident,10)
    if ident=='T01':
        exact(s,'Comprehensive development deck: Draft 11 • 16 November 2026','Main-base reconciliation • verified evidence and proposed scripts',14)
    elif ident=='M02':
        exact(s,'The group maximises joint profit and applies one mark-up to the true marginal cost. The illustrative price falls from 9 to 6.','Teaching example, not an estimated $3 case saving. Real efficiencies depend on contracts and pass-through.',17)
    elif ident=='M04':
        exact(s,'Equilibrium path: the rival offers Low, Turner accepts, and both earn (10, 90).','SPE: Low, AA → (10,90). AA = Accept after Low and after High.',17)
    elif ident=='M08':
        # Original forecast rows have overlapping empty box tails; tighten them.
        for sh in s.shapes:
            if sh.has_text_frame and sh.text in ['+$0.22 to +$0.60',"rivals' retail prices",'−$0.26',"DIRECTV's retail price"]:
                sh.height=Inches(.34)
        for sh in s.shapes:
            if sh.has_text_frame and sh.text.startswith('The saving already counted.'):
                replace_shape(sh,'EDM is already counted. $352m was AT&T’s saving—not an automatic consumer saving.',16)
    elif ident=='M10':
        # Preserve the base comparison table and fix the forecast attribution.
        for sh in s.shapes:
            if sh.has_table:
                for row in sh.table.rows:
                    for c in row.cells:
                        if '52 cents' in c.text:
                            for p in c.text_frame.paragraphs:
                                for r in p.runs:r.text=r.text.replace('At trial the defence\'s expert said 52 cents','Trial testimony: −$0.52, a distinct reported specification')
        exact(s,"The tree's 20 and 5 are illustrative. They are not computed from the fee equation. This comparison isolates the revised forecast assumptions.",'Retail scenarios ≠ calibrated game payoffs. Reversing the prediction shows sensitivity, not truth.',16)
    elif ident=='M11':
        exact(s,'This is a binding dispute-resolution mechanism for the carriage fee.','Binding award + continued carriage. Seven years; covered Turner programming, not HBO.',17)
    elif ident=='M12':
        exact(s,'SPE selected by acceptance on a tie: Low, AA. Turner accepts Low (10 = 10) and High (30 > 10).','Selected SPE: Low, AA (accept on a tie). Without that rule, Low,RA is another SPE.',17)
    elif ident=='M15':
        base(s,d['title'],d['speaker'],ident,[49,46])
        f=ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png'
        with Image.open(f) as im:w,h=im.size
        s.shapes.add_picture(str(f),Inches(.72),Inches(2.0),width=Inches(6.45),height=Inches(6.45*h/w))
        text(s,'Affiliate Revenue Index\n2014 = 100',8.1,2.08,4.3,1,size=25,bold=True)
        text(s,'Solid: Turner\nDashed: other basic cable\n(excludes NBCU)',8.1,3.4,4.3,1.35,size=22)
        text(s,'Merger + protection\n+ existing contracts.\nNo no-merger path.',8.1,5.05,4.3,1.15,size=22,bold=True,color=TEAL)
        text(s,'Chapter authors worked for AT&T. Not a household bill or a causal merger-effect estimate.',.85,6.52,11.7,.35,size=18,color=MUTED)
    elif ident=='M17':
        exact(s,"A vertical merger can raise a supplier's bargaining power in general. The DOJ had not shown it for this merger.\nEvidence that earlier vertical mergers in the industry had not raised fees carried more weight.\nAs a further reason, the arbitration offer would affect negotiations. Existing long-term contracts would also matter until at least 2021.",'The DOJ did not establish the claimed leverage effect for this transaction on the accepted record.\nCalibration and prior-transaction comparisons mattered; arbitration and existing contracts added support.\nThe court did not balance proven harm against consumer savings; the appeal did not validate every defence input.',15)
        exact(s,'Our model illustrates why arbitration matters. The ruling also rested on case-specific evidence and existing contracts.','Clearance is not proof of zero harm or consumer benefit. Arbitration was not the only reason.',16)
    elif ident=='M19':
        base(s,d['title'],d['speaker'],ident,[49,46,7])
        text(s,'For this merger, usable arbitration with continued carriage\nstrengthens the case for allowing the deal.',.9,2.12,11.5,1.4,size=29,bold=True,color=TEAL)
        for y,head,body in [(3.7,'Incentives','Targets the disagreement option behind alleged harm.'),(4.6,'Evidence','Disputed magnitude; observations are not causal proof.'),(5.5,'Conditions','Usable, lasting protection; consumer pass-through.')]:
            text(s,head,.95,y,2.35,.48,size=24,bold=True);text(s,body,3.45,y,8.8,.52,size=23)
        ribbon(s,'Conditional clearance—not a claim that the merger was proven harmless.',6.28,size=22)
    # Proposed script replaces obsolete authorship/ownership notes on the timed slides.
    refs='\n\n'.join(f'[{i}] {SOURCES[i]["title"]}\n{SOURCES[i]["url"]}' for i in d['references'])
    s.notes_slide.notes_text_frame.text=f"MAIN-BASE RECONCILED SCRIPT — {d['speaker']} — target {d['seconds']} seconds\n\n{d['script']}\n\nBASE PROVENANCE\nA6 Comprehensive Development Deck - Main.pptx physical slide {n if n else 'new addition'}; original layout retained unless recorded otherwise.\n\nSOURCES\n{refs}\n\nCOURSE / MODEL BOUNDARIES\nLow (10,90); High (30,70). Blackout fallbacks (0,0),(20,0),(5,0); assumed costless arbitration (10,90), acceptance-on-a-tie selection. Complete strategy specified after both offers. Nash bargaining is a separate model; producer-profit points do not measure consumer welfare. Precise inspected native/PDF locators and taught/supplied/non-assessed boundaries: complete-pack/LECTURE-CONNECTIONS.md. Markups §§2.2–2.2.1; backward induction §11.1; retail best responses §8; repeated games §§12.1–12.5; evidence §§7.2–7.7.2; two-part tariff §3.3.1. Proposed scripts and times require team approval and rehearsal without notes."
    s._element.attrib.pop('show',None);main.append(s)
    manifest.append({'id':ident,'base_slide':n,'hidden':False,'speaker':d['speaker'],'seconds':d['seconds']})

backups=[]
for n,s in enumerate(original,1):
    if s in main:continue
    ident=f'B{len(backups)+1:02}'
    s._element.set('show','0')
    for sh in s.shapes:
        if sh.has_text_frame and re.fullmatch(r'\d+\s*/\s*55',sh.text.strip()):replace_shape(sh,ident,10)
    old=s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
    if n==47:old+='\n\nHISTORICAL ALTERNATIVE GRID ONLY. The 50/60/55/45 grid is archived for provenance, not used in the active talk or its model checks.'
    s.notes_slide.notes_text_frame.text=f'BACKUP / NOT IN TIMED SHOW\nMain base original slide {n}.\n\n'+old+'\n\nREVIEW CAUTIONS\nLifetime values $1,324/$821 are not monthly m; 10%/20% are outside-option allocation assumptions, not observed blackout-leaver shares or d. Arbitration 10/90 continuation is assumed; tie selection is explicit. $352m is AT&T saving, not consumers. Court clearance, descriptive outcomes and policy judgment are distinct. See source-index backup and complete-pack/LECTURE-CONNECTIONS.md for verified anchors.'
    if n==2:
        # Keep the planning table but replace its obsolete timing and numerical labels.
        for sh in s.shapes:
            if sh.has_table:
                times=['2:55','2:45','2:45','2:45','2:45']
                for k,row in enumerate(list(sh.table.rows)[1:]):row.cells[len(row.cells)-1].text=times[k]
        for sh in s.shapes:
            if sh.has_text_frame and sh.text.startswith('The rival offers a low fee'):
                replace_shape(sh,'Planning: 14:15 including 20s handovers; 45s reserve. 20 visible slides; development detail hidden. Timings are not measured.',14)
        s.notes_slide.notes_text_frame.text='BACKUP / NOT IN TIMED SHOW\nMain base planning table; updated budget 14:15 including20 seconds handovers and45 seconds reserve. Joel175 seconds including title; others165 each. Unrehearsed proposed scripts. Rejection payoffs are illustrative, not empirical calibration.'
    if n==3:
        t=title_shape(s)
        if t:replace_shape(t,'Course foundations and case-specific extensions',27)
        for sh in s.shapes:
            if sh.has_table:
                # Preserve detailed concept map, avoid claiming exact number of lecture-derived models.
                for row in sh.table.rows:
                    for c in row.cells:
                        if 'Lecture 4, sequential games' in c.text:c.text='Verified notes §11.1: backward induction'
    backups.append(s);manifest.append({'id':ident,'base_slide':n,'hidden':True})

for title,ids in [('Sources: courts and the original report',[46,7,55]),('Sources: chapter and verified lecture notes',[49])]:
    s=prs.slides.add_slide(prs.slide_layouts[0]);ident=f'B{len(backups)+1:02}'
    base(s,title,'Team',ident,ids,backup=True)
    if len(ids)>1:
        entries=[('District court, 12 June 2018','Calibration, prior-transaction evidence, contracts and arbitration.\nPreserved district-ocr.txt; legal/appendix-court-source-notes.md.'),('Appeal, 26 February 2019','Increased-leverage theory; $352m belongs to AT&T, not consumers.\nOpinion pp.33–34; no proven-harm-versus-efficiencies balancing.'),('Original public report','Turner 9% ≠ Suddenlink benchmark 9.4%. Wholesale $0.76 ≠ retail $0.27.\nExact source checks: research-at-t-time-warner/08-primary-report-checks.md.')]
    else:
        entries=[('Assigned Chapter 5 and Figure 2','Carlton et al., §§IV–V and technical appendix; authors worked for AT&T.\nAffiliate Revenue Index 2014=100; comparison excludes NBCU.'),('Verified lecture-note starts (printed/viewer)','Backward induction §11.1: clean 111/115. Markups §2.2: 14/18.\nRepeated games §12.1: 116/120. Two-part tariff §3.3.1: 32/36.'),('Reading and source boundaries','complete-pack/LECTURE-CONNECTIONS.md and EVIDENCE-AND-VERIFICATION.md.\nCase machinery is not attributed wholesale to the lecture notes.')]
    for i,(head,body) in enumerate(entries):
        text(s,head,.85,2.1+i*1.4,11.6,.5,size=23,bold=True);text(s,body,.85,2.65+i*1.4,11.6,.76,size=20)
    s.notes_slide.notes_text_frame.text='BACKUP / SOURCES\n\n'+'\n\n'.join(f'[{i}] {SOURCES[i]["title"]}\n{SOURCES[i]["url"]}' for i in ids)
    s._element.set('show','0');backups.append(s);manifest.append({'id':ident,'base_slide':None,'hidden':True})

# Same-package reorder; no cross-deck cloning, no original base slide discarded.
by_part={s.part:e for s,e in zip(list(prs.slides),list(prs.slides._sldIdLst))}
for e in list(prs.slides._sldIdLst):prs.slides._sldIdLst.remove(e)
for s in main+backups:prs.slides._sldIdLst.append(by_part[s.part])
prs.core_properties.title='AT&T / Time Warner — Main-base reconciliation'
prs.core_properties.comments='Actual Main (Draft11) package used. All55 original slides retained; unselected development slides hidden. Inputs preserved.'
prs.save(OUT)
for i,r in enumerate(manifest,1):r['physical']=i
for v in INPUTS.values():assert sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256']
result={'output':str(OUT),'base':str(source),'main_count':len(main),'hidden_backup_count':len(backups),'physical_count':len(main)+len(backups),'manifest':manifest,'text_fits':fits,'timing_seconds':sum(d['seconds'] for d in SPEC['main'])+20,'retained_originals':55,'new_slides':4}
(HERE/'build-manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
lines=['# Main-base reconciliation','',f'Actual base: `{source}` (title states Draft 11). Output: `{OUT}`.','',
'## What changed relative to the Draft 5 reconciliation','',
'- Used the actual Main package, not v6 renamed or recreated. All 55 original Main slides remain in the output, with the original native objects and layout compositions retained on selected main slides. Two new main slides and two source-index backups are additions.',
'- Retained the expanded Joel introduction: case, original numerical EDM visual, differentiated oligopolies and pre-merger tree.',
'- Retained Main’s order of Ethan’s arguments: weaker recapture and input forecasts first, baseball arbitration and its protected tree second.',
'- Kept the court outcome with Matteo rather than moving it to Siheon. Replaced the stale Siheon-labelled notes on that slide with a Matteo script.',
'- Retained both original retail-pricing matrices as separate slides rather than v6’s combined new visual.',
'- Reused the original source chart and the generated conditional-conclusion visual; added source-index backups and proposed scripts. These additions do not replace the Main base.',
'- Reapplied every substantive correction: consistent 10/90–30/70 game, 20/5 recapture examples, threshold10; arbitration tie selection rather than guaranteed equality; monthly/lifetime units; outside-option versus diversion; source-specific forecast variants; court/evidence/welfare distinctions.',
'- Corrected hidden development slides too, including the mislabeled four-input comparison, old55/45/50 spoken scripts, and the five-assumption list. Historical alternative-grid appendix is retained explicitly as archive, not active theory.',
'- Changed unsupported fonts to installed Liberation Sans/Serif for reliable rendering, shortened title boxes to prevent invisible collisions, and preserved the Main blue/teal design and native diagram geometries.',
'- Every unselected development slide is actually hidden. Timing target14:15 incl.20s handovers with45s reserve; not measured rehearsal.','',
'## Every original Main slide','', '| Original Main slide | Output destination |','|---|---|']
for n in range(1,56):
    r=next(r for r in manifest if r['base_slide']==n)
    lines.append(f'| {n} | physical {r["physical"]}: {r["id"]} — '+('hidden development backup' if r['hidden'] else 'timed main show')+' |')
lines+=['','## Deliverables','', '- PowerPoint: `'+str(OUT)+'`','- PDF preview: `render/'+OUT.stem+'.pdf`','- `SPEAKER-SCRIPTS.md`: identical proposed scripts to PPTX notes.','- `main-blueprint.json`: active Main-based content/timing/provenance.','- `verification.json`: checks and model/render results.','', '## Remaining limits','', 'Team approval and measured rehearsal without notes are still needed. LibreOffice export is checked, not the final PowerPoint/Keynote machine. Original Main, Draft5, v6 and research/reference inputs are unchanged. No external research or reference rebuilds. Earlier detailed theory documents remain reference material; their old payoff illustrations do not override this deck’s common grid.']
(HERE/'RECONCILIATION.md').write_text('\n'.join(lines)+'\n')
(HERE/'SPEAKER-SCRIPTS.md').write_text('# Main-base proposed scripts\n\nTimings are preparation budgets, not measurements.\n\n'+'\n\n'.join(f"## {d['id']} — {d['speaker']} — {d['seconds']}s\n\n{d['title']}\n\n{d['script']}" for d in SPEC['main']))
print(json.dumps({k:v for k,v in result.items() if k not in ['manifest','text_fits']},indent=2))
print('FIT FAILURES',json.dumps([f for f in fits if not f['fits']]))
