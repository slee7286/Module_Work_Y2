"""Reconcile the actual Draft 5 package, not a recreation of the older deck.

Preserves selected detailed Draft 5 slides; reconstructs only the timed main
slides and four backups that need substantive corrections. All inputs read-only.
"""
from pathlib import Path
from hashlib import sha256
import json
import re
import subprocess
from collections import Counter
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
SPEC=json.loads((HERE/'reconciled-blueprint.json').read_text())
INPUTS=json.loads((HERE/'inputs.json').read_text())
PACK=HERE.parent/'complete-pack'
SOURCES={s['id']:s for s in json.loads((HERE.parent/'support/sources-ledger.json').read_text())['sources']}
DRAFT=Path(INPUTS['draft5']['path'])
OUT=ROOT/'Group Work'/SPEC['output_name']
FIG=ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png'
BG='FFFFFF';NAVY='14213D';TEAL='137C79';RED='AB4C3B';MUTED='596575';PALE='E5F2EF';LIGHT='EDF0F5';RULE='D9DFE7'
FONT='Liberation Sans';SERIF='Liberation Serif'
for label,query in [('regular',FONT),('bold',FONT+':style=Bold')]:
    file=subprocess.check_output(['fc-match','-f','%{file}',query],text=True).strip()
    pdfmetrics.registerFont(TTFont(label,file))
prs=Presentation(DRAFT)
original=list(prs.slides)
original_ids=list(prs.slides._sldIdLst)
fits=[];manifest=[]


def clear(slide):
    for s in list(slide.shapes):
        s._element.getparent().remove(s._element)
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=RGBColor.from_string(BG)


def box(slide,x,y,w,h,color):
    s=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid();s.fill.fore_color.rgb=RGBColor.from_string(color);s.line.fill.background()
    return s


def text(slide,value,x,y,w,h,size=23,bold=False,color=NAVY,align=None,font=FONT):
    s=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=s.text_frame;tf.clear();tf.word_wrap=True;tf.auto_size=MSO_AUTO_SIZE.NONE
    tf.margin_left=tf.margin_right=Inches(.02);tf.margin_top=tf.margin_bottom=Inches(.015)
    tf.vertical_anchor=MSO_ANCHOR.TOP
    for i,line in enumerate(value.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line
        p.font.name=font;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=RGBColor.from_string(color)
        p.space_before=Pt(0);p.space_after=Pt(0);p.line_spacing=1.12
        if align is not None:p.alignment=align
    if font==FONT:
        lines=0
        for hard in value.split('\n'):
            current='';lines+=1
            for word in hard.split():
                trial=(current+' '+word).strip()
                if current and pdfmetrics.stringWidth(trial,'bold' if bold else 'regular',size)>w*72-4:
                    lines+=1;current=word
                else:current=trial
        fits.append({'text':value,'size':size,'required':round(lines*size*1.12+3,2),'available':h*72,'fits':lines*size*1.12+3<=h*72+2})
    return s


def center(slide,value,x,y,w,h,**kwargs):
    return text(slide,value,x,y,w,h,align=PP_ALIGN.CENTER,**kwargs)


def line(slide,x1,y1,x2,y2,color=RULE,width=1.5):
    s=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    s.line.color.rgb=RGBColor.from_string(color);s.line.width=Pt(width)
    return s


def base(slide,title,speaker,ident,refs=None,backup=False):
    clear(slide)
    text(slide,'BACKUP • NOT IN TIMED SHOW' if backup else 'MICROECONOMICS 2 • TEAM A6',.65,.3,8,.3,size=12,bold=True,color=MUTED)
    text(slide,title,.65,.83,12.0,.95,size=31,bold=True,font=SERIF)
    line(slide,.67,1.84,12.67,1.84)
    line(slide,.67,6.91,12.67,6.91)
    label='Sources: '+', '.join(f'[{x}]' for x in refs) if refs else 'Illustrative game • not an estimated AT&T profit allocation'
    text(slide,label,.67,7.03,9.8,.24,size=10,color=MUTED)
    text(slide,f'{speaker} · {ident}',10.6,7.03,2.05,.24,size=10,color=MUTED,align=PP_ALIGN.RIGHT)


def ribbon(slide,value,y=6.15,size=22,color=NAVY):
    box(slide,.7,y,11.93,.57,PALE)
    text(slide,value,.84,y+.075,11.65,.43,size=size,bold=True,color=color)


def card(slide,title,body,x,y,w,h,color=LIGHT,title_size=23,body_size=22):
    box(slide,x,y,w,h,color)
    text(slide,title,x+.18,y+.15,w-.36,.7,size=title_size,bold=True,color=TEAL if color==PALE else NAVY)
    text(slide,body,x+.18,y+.85,w-.36,h-.85,size=body_size)


def tree(slide,fallback,reply,chosen,conclusion,caution,arbitration=False):
    # Same proposer, offer menu and payoff order in all four regimes.
    center(slide,'Rival offers',5.0,2.0,3.3,.45,size=24,bold=True)
    for i,cx in enumerate([3.35,9.98]):
        c=TEAL if chosen==i else RULE
        line(slide,6.67,2.5,cx,3.16,c,3.5 if chosen==i else 1.8)
        box(slide,(6.67+cx)/2-.66,2.61,1.32,.42,BG)
        center(slide,'Low' if i==0 else 'High',(6.67+cx)/2-.66,2.61,1.32,.42,size=21,bold=True)
        center(slide,'Turner replies',cx-1.5,3.25,3,.45,size=23,bold=True)
        for j,(lx,action,payoff) in enumerate([(cx-1.65,'Accept',(10,90) if i==0 else (30,70)),(cx+1.65,'Reject',fallback)]):
            best=reply[i]==action
            c=TEAL if best else RULE
            line(slide,cx,3.77,lx,4.75,c,3.3 if best else 1.8)
            box(slide,(cx+lx)/2-.68,4.0,1.36,.42,BG)
            center(slide,action,(cx+lx)/2-.68,4.0,1.36,.42,size=20,color=TEAL if best else MUTED,bold=best)
            center(slide,f'({payoff[0]}, {payoff[1]})',lx-1.02,4.88,2.04,.48,size=27,bold=True,color=TEAL if best else MUTED)
    text(slide,'Payoff order: (Turner-side owner, rival). All values are illustrative.',.8,5.57,11.7,.38,size=18,color=MUTED)
    ribbon(slide,conclusion,6.03,size=21)
    text(slide,caution,.8,6.65,11.7,.22,size=12,color=RED if arbitration else MUTED)


def table(slide,rows,x,y,w,h,widths=None,size=21,highlight=None):
    s=slide.shapes.add_table(len(rows),len(rows[0]),Inches(x),Inches(y),Inches(w),Inches(h))
    t=s.table
    if widths:
        for c,width in zip(t.columns,widths):c.width=Inches(width)
    for ri,row in enumerate(rows):
        for ci,value in enumerate(row):
            cell=t.cell(ri,ci);cell.text=value;cell.margin_left=Inches(.09);cell.margin_right=Inches(.09)
            cell.margin_top=Inches(.08);cell.margin_bottom=Inches(.04)
            cell.fill.solid();cell.fill.fore_color.rgb=RGBColor.from_string(NAVY if ri==0 else PALE if highlight and (ri,ci) in highlight else LIGHT if ci==0 else BG)
            for p in cell.text_frame.paragraphs:
                p.font.name=FONT;p.font.size=Pt(size);p.font.bold=ri==0 or ci==0 or bool(highlight and (ri,ci) in highlight)
                p.font.color.rgb=RGBColor.from_string('FFFFFF' if ri==0 else NAVY)
                p.space_before=p.space_after=Pt(0)
    return s


def main_notes(slide,d):
    out=[f"RECONCILED PROPOSED SCRIPT — {d['speaker']} — {d['seconds']} seconds",d['script'],
         'RECONCILIATION PROVENANCE',f"Draft 5 source slide(s): {', '.join(map(str,d['draft5_sources']))}. Reviewed v4 counterparts: {', '.join(map(str,d['reviewed_sources']))}."]
    if d.get('lecture'):out+=['VERIFIED COURSE CONNECTION',d['lecture']]
    out+=['EVIDENCE AND LOCATORS']
    for i in d['references']:out += [f"[{i}] {SOURCES[i]['title']}\n{SOURCES[i]['url']}"]
    out+=['PREPARATION STATUS','Proposed team script, not an approved or rehearsed transcript. Main show uses the Draft 5 common grid: Low (10,90); High (30,70); blackout (0,0), (20,0) or (5,0); arbitration continuation (10,90). No fifty-fifty award claim. Slides/scripts are for preparation; the assessed talk does not permit notes. Exact course passages and source locators remain in complete-pack/LECTURE-CONNECTIONS.md and EVIDENCE-AND-VERIFICATION.md.']
    if d['id']=='R08':out+=['MODEL SELECTION','Without acceptance-on-a-tie, (Low,AA) and (Low,RA) are both SPE. (Low,AR) and (Low,RR) are Nash but not subgame perfect. All produce the same (10,90) payoff in this restricted costless continuation example.']
    slide.notes_slide.notes_text_frame.text='\n\n'.join(out)


main=[]
for d in SPEC['main']:
    slide=original[d['base_slide']-1] if d['base_slide'] else prs.slides.add_slide(prs.slide_layouts[0])
    base(slide,d['title'],d['speaker'],d['id'],d['references'])
    i=d['id']
    if i=='T01':
        clear(slide);slide.background.fill.solid();slide.background.fill.fore_color.rgb=RGBColor.from_string(NAVY)
        text(slide,'MICROECONOMICS 2 • TEAM A6',.8,.65,11,.5,size=16,color='D8E5E7')
        text(slide,'AT&T / Time Warner',.8,2.0,11.7,.95,size=48,color='FFFFFF',font=SERIF,bold=True)
        text(slide,'Bargaining, arbitration and what the outcome establishes',.82,3.35,11.6,.85,size=28,color='FFFFFF')
        text(slide,'Joel Wat · Jack Rose · Ethan Gunasekharan\nSiheon Lee · Matteo Hidajat',.82,5.0,11.5,.9,size=21,color='D8E5E7')
        text(slide,'Reconciled from teammate Draft 5 and the reviewed evidence pack • 16 November 2026',.82,6.65,11.6,.4,size=13,color='D8E5E7')
    elif i=='R01':
        box(slide,4.05,2.05,5.15,1.0,LIGHT)
        center(slide,'Turner / Time Warner\nCNN • TNT • TBS',4.15,2.16,4.95,.8,size=23,bold=True)
        for x,heading,sub in [(.85,'AT&T distribution','DIRECTV • U-verse'),(7.65,'Rival distributors','DISH • Comcast • Cox')]:
            box(slide,x,4.13,4.8,1.06,PALE if x<2 else LIGHT)
            center(slide,heading+'\n'+sub,x+.12,4.27,4.56,.85,size=23,bold=True)
        line(slide,5.45,3.05,3.2,4.05,NAVY,2);line(slide,7.72,3.05,10.0,4.05,NAVY,2)
        center(slide,'Same owner\nafter June 2018',.92,2.95,3.35,.95,size=21,color=TEAL,bold=True)
        center(slide,'Channels for a\nper-subscriber fee',8.75,2.98,3.8,.95,size=21,color=MUTED)
        text(slide,'Differentiated oligopolies + entry barriers → bargaining power',.9,5.58,11.6,.5,size=25,bold=True)
        text(slide,'Vertical integration does not directly remove a distributor.',.9,6.28,11.5,.45,size=22,color=MUTED)
    elif i=='R02':
        text(slide,'Teaching assumption: constant absolute demand elasticity 3; mark-up multiplier 1.5',.85,2.05,11.6,.6,size=22,color=MUTED)
        card(slide,'Separate owners','Cost 4 → wholesale fee 6\n→ retail price 9',.85,2.95,5.62,2.35,body_size=29)
        card(slide,'Integrated owner','Cost 4 → retail price 6\nOne marginal mark-up',6.85,2.95,5.62,2.35,color=PALE,body_size=29)
        ribbon(slide,'Potential efficiency—not a calibrated $3 consumer saving.',6.04,size=23)
    elif i=='R03':
        tree(slide,(0,0),['Accept','Accept'],0,'SPE: Low, AA → (10, 90). Turner accepts after either offer.','AA means Accept after Low, Accept after High. Restricted offer menu, complete information.')
    elif i=='R04':
        tree(slide,(20,0),['Reject','Accept'],1,'SPE: High, RA → (30, 70). A blackout need not occur.','Common ownership internalises net DIRECTV recapture. The 20 is illustrative, not a case estimate.')
    elif i=='R05':
        text(slide,'Each distributor chooses price 8 or 10. Payoffs: (A profit, B profit).',.8,2.0,11.8,.55,size=23)
        for x,heading,rows,hi in [(.8,'Both input costs = 2',[['A / B','B: 8','B: 10'],['A: 8','(42,42)','(45,40)'],['A: 10','(40,45)','(44,44)']],{(1,1)}),(6.9,'Only B’s input cost rises to 4',[['A / B','B: 8','B: 10'],['A: 8','(42,28)','(45,30)'],['A: 10','(40,30)','(44,33)']],{(1,2)})]:
            text(slide,heading,x,2.85,5.55,.6,size=23,bold=True)
            table(slide,rows,x,3.65,5.5,1.8,size=23,highlight=hi)
        ribbon(slide,'Retail equilibrium: (8,8) → (8,10). Pass-through is possible, not guaranteed.',6.05,size=21)
        text(slide,'Invented demand and profit calculations are in the retail-pricing backup.',.8,5.67,11.7,.35,size=17,color=MUTED)
    elif i=='R06':
        center(slide,'Δw = (1 − α) × m × L̄ × d',.9,2.08,11.5,.7,size=34,bold=True)
        center(slide,'Rival’s weight × contribution × departures × conditional diversion',.85,2.93,11.6,.5,size=23)
        card(slide,'+$0.76','Turner wholesale fee\nper rival subscriber / month',.85,3.8,5.55,1.85,body_size=23,title_size=32)
        card(slide,'+$0.27','Average retail bill\nper subscriber / month',6.85,3.8,5.55,1.85,color=PALE,body_size=23,title_size=32)
        text(slide,'Relative to no merger. Money and discounted loss horizons must be matched.',.85,5.85,11.7,.43,size=19,color=MUTED)
        text(slide,'Retail result already nets the efficiency channel; $352m is AT&T’s saving, not consumers’.',.85,6.4,11.7,.4,size=19,bold=True)
    elif i=='R07':
        for x,n,t,b in [(.8,'1','Negotiation fails','Covered distributor\ninvokes its right'),(4.94,'2','Final offers','Turner and rival\nsubmit separate terms'),(9.08,'3','Binding choice','Neutral arbitrator\nselects one whole offer')]:
            box(slide,x,2.25,3.45,2.2,LIGHT);text(slide,n,x+.15,2.4,3.1,.5,size=30,color=TEAL,bold=True)
            text(slide,t,x+.15,3.05,3.15,.5,size=23,bold=True)
            text(slide,b,x+.15,3.65,3.15,.7,size=20)
        ribbon(slide,'Channels remain on during arbitration. Neither side can veto the award.',4.95,size=23)
        text(slide,'Historical offer: about 1,000 distributors • seven years • Turner coverage, not HBO',.85,5.85,11.7,.6,size=22)
        text(slide,'Not averaging; not an equal-profit rule; not a court-imposed agreed remedy.',.85,6.5,11.7,.35,size=19,color=RED)
    elif i=='R08':
        tree(slide,(10,90),['Accept','Accept'],0,'With acceptance on a tie: Low, AA → (10, 90).','Assume a costless (10,90) arbitration continuation. Without the tie rule, another SPE exists.',True)
    elif i=='R09':
        card(slide,'Different mechanism','Blackout payoff: 20 → 5\nLow is accepted: 10 > 5\nOnly supplier fallback changes.',.8,2.15,5.6,2.52,body_size=24)
        card(slide,'Different retail forecast','DOJ inputs: +$0.27\nDefence / chapter: −$0.48\nTrial testimony: −$0.52',6.85,2.15,5.6,2.52,color=PALE,body_size=24)
        text(slide,'Wholesale-game threshold = 10. The 20 and 5 are not derived from the retail forecasts.',.85,4.97,11.7,.8,size=22,bold=True)
        text(slide,'Forecasts: average monthly bill relative to no merger; distinct reported specifications.',.85,5.78,11.7,.55,size=21,color=MUTED)
        text(slide,'A reversed simulation demonstrates sensitivity—not which inputs are true.',.85,6.45,11.7,.35,size=20,color=RED)
    elif i=='R10':
        for x,title,body in [(.8,'Turner’s offer','Binding contractual option\nDOJ did not accept it\nas an agreed remedy'),(4.94,'Courts’ decision','District court: June 2018\nAffirmed: February 2019\nClaim not established'),(9.08,'Economic meaning','Calibration + prior evidence\nContracts + arbitration\nNot a welfare finding')]:
            card(slide,title,body,x,2.15,3.45,2.9,body_size=21,title_size=23)
        ribbon(slide,'Arbitration was additional support—not the only reason the defence won.',5.65,size=22)
        text(slide,'Court clearance ≠ proof of zero harm, an exact defence estimate, or consumer benefit.',.85,6.45,11.7,.4,size=21,color=RED)
    elif i=='R11':
        items=[('α: bargaining weight','Equal weights assumed.\n71% is a sensitivity threshold,\nnot measured 70/30.'),('L̄: departures','9% Turner input ≠ 9.4% benchmark.\n4.8% is a trend-corrected\nbenchmark, not a joint worksheet.'),('d: conditional diversion','10% / 20% are outside-option\nassumptions—not DIRECTV\ndiversion or observed leavers.'),('m: contribution','Trial values $1,324 / $821\nare lifetime values, not\nmonthly contribution margins.')]
        for n,(title,body) in enumerate(items):card(slide,title,body,.8+(n%2)*6.05,2.08+(n//2)*2.06,5.65,1.88,body_size=21,title_size=23,color=PALE if n==3 else LIGHT)
        text(slide,'Factors multiply; source horizons and definitions must be kept consistent.',.85,6.5,11.7,.35,size=20,bold=True)
    elif i=='R12':
        with Image.open(FIG) as im:iw,ih=im.size
        width=6.45;slide.shapes.add_picture(str(FIG),Inches(.72),Inches(2.0),width=Inches(width),height=Inches(width*ih/iw))
        text(slide,'Affiliate Revenue Index\n2014 = 100',8.25,2.02,4.25,1.0,size=25,bold=True)
        text(slide,'Solid: Turner\nDashed: other basic cable\n(excludes NBCU)',8.25,3.27,4.25,1.4,size=22)
        text(slide,'Observed under arbitration\nand existing contracts.\nNo no-merger path.',8.25,4.99,4.25,1.2,size=22,color=TEAL,bold=True)
        text(slide,'Chapter authors worked for AT&T. The measure is not a household bill or a causal merger effect.',.83,6.54,11.8,.3,size=17,color=MUTED)
    elif i=='R13':
        rows=[['Regime','Continuation','Selected outcome'],['Before merger','(0,0)','Low → (10,90)'],['Blackout leverage','(20,0)','High → (30,70)'],['Protected arbitration','(10,90)','Low → (10,90)*'],['Weaker recapture','(5,0)','Low → (10,90)']]
        table(slide,rows,.8,2.12,11.7,3.5,widths=[4.3,3.1,4.3],size=24)
        text(slide,'*Assumed award; acceptance-on-a-tie selection. All profit points are illustrative.',.85,5.89,11.7,.45,size=19,color=MUTED)
        text(slide,'A fixed producer-profit total is not a measure of consumer welfare.',.85,6.48,11.7,.4,size=22,bold=True)
    elif i=='R14':
        for x,title,body in [(.8,'Protection','Usable and enforceable?\nRelevant coverage?\nWhat after seven years?'),(4.94,'Future rounds','Future bargaining can matter.\nReputation is a hypothesis,\nnot a solved case result.'),(9.08,'Consumer benefit','Do savings reach buyers?\nCould a two-part contract\ndeliver them without merger?')]:
            card(slide,title,body,x,2.23,3.45,3.05,body_size=21,title_size=24)
        text(slide,'HBO / DISH: a scope warning, not a test of protected Turner arbitration.',.85,5.75,11.7,.5,size=22,color=RED)
        text(slide,'Comcast / NBCU evidence is consistent with the view, but does not isolate arbitration.',.85,6.42,11.7,.45,size=20,color=MUTED)
    elif i=='R15':
        text(slide,'For this merger, usable arbitration with continued carriage\nstrengthens the case for allowing the deal.',.9,2.12,11.5,1.4,size=29,bold=True,color=TEAL)
        for y,head,body in [(3.65,'Incentives','Targets the disagreement option behind the alleged harm.'),(4.55,'Evidence','Disputed magnitude; observations are not causal proof.'),(5.45,'Conditions','Usable, lasting protection; consumer pass-through.')]:
            text(slide,head,.95,y,2.35,.48,size=24,bold=True)
            text(slide,body,3.45,y,8.8,.52,size=23)
        ribbon(slide,'Conditional clearance—not a claim that the merger was proven harmless.',6.24,size=23)
    main_notes(slide,d)
    slide._element.attrib.pop('show',None)
    main.append(slide)
    manifest.append({'id':i,'draft5_slide':d['base_slide'],'sources':d['draft5_sources'],'speaker':d['speaker'],'seconds':d['seconds'],'hidden':False})

# Keep actual detailed teammate slides instead of cloning them between packages.
# Correct material inconsistencies in the retained backups as well as the main show.
backups=[]
for number in SPEC['backup_draft5_slides']:
    slide=original[number-1];ident=f'B{len(backups)+1:02}'
    if number==2:
        base(slide,'Presentation plan and rehearsal budget','Team',ident,backup=True)
        rows=[['Speaker','Main slides','Target'],['Joel','T01, R01–R03','2:55 incl. title'],['Jack','R04–R06','2:45'],['Ethan','R07–R09','2:45'],['Siheon','R10–R12','2:45'],['Matteo','R13–R15','2:45']]
        table(slide,rows,.8,2.05,11.7,3.9,widths=[3.3,5,3.4],size=23)
        text(slide,'14:15 incl. handovers (20s). Reserve: 45s. Rehearsal still required.',.9,6.35,11.5,.5,size=22,bold=True)
        notes='Planning only. Timing is a budget, not a measured rehearsal. Five equal 165-second content blocks, a 10-second title and 20 seconds of handovers. Do not read development material or sources during the timed show.'
    elif number==3:
        base(slide,'Course foundations and case extensions','Team',ident,backup=True)
        rows=[['Foundation in verified notes','Application / boundary'],['Opportunity cost; mark-ups (§§1.5,2.2)','Contribution and EDM: vertical application is an extension.'],['Best responses; sequential games (§§8,11.1)','Retail matrices and backward induction; separate from Nash bargaining.'],['Controls / counterfactuals (§§7.2–7.7.2)','Natural-experiment transfer and treatment-versus-trend.'],['Repeated games (§§12.1–12.5)','Future contracting incentives; not proof of case conduct.'],['Two-part tariffs (§3.3.1); welfare (§§2.3–2.7)','Merger-specific efficiencies and consumer-versus-producer gains.']]
        table(slide,rows,.8,2.05,11.7,4.05,widths=[5,6.7],size=18)
        text(slide,'Case extensions: Nash bargain, fee equation, arbitration and merger simulation.',.85,6.45,11.7,.35,size=18,bold=True)
        notes='Replaces an unverified exact count of lecture-derived concepts. Precise copied-note native/PDF locations and direct/supplied/non-assessed boundaries are in complete-pack/LECTURE-CONNECTIONS.md. Formal reputation analysis is explicitly non-assessed; oral intuition is distinct. Sequential-game teaching timing is not inferred from a folder date.'
    elif number==22:
        base(slide,'Fee increment: match the money and loss horizons','Ethan / Siheon',ident,[49,55],backup=True)
        center(slide,'Δwᵢ = (1 − α) m L̄ dᵢ',.8,2.05,11.7,.65,size=33,bold=True)
        rows=[['Term','Meaning and qualification'],['α','Turner bargaining weight; 1 − α is the rival weight.'],['m','Contribution per recaptured subscriber; not an unconverted lifetime value.'],['L̄','Relevant departure / discounted-loss object over the model horizon.'],['dᵢ','Share of those departures diverted to DIRECTV, not the outside-option share.']]
        table(slide,rows,.8,3.0,11.7,2.85,widths=[2.2,9.5],size=22)
        text(slide,'Raw share × lifetime value does not automatically give a monthly fee.',.9,6.3,11.5,.5,size=21,bold=True)
        notes='Use the chapter’s discounted-loss and monetary conventions consistently. No invented lifetime-to-monthly conversion. The public report forecast $0.76 per rival subscriber per month; the schematic expression alone does not reconstruct the calibrated forecast. Source: complete-pack/THEORY-EXPLAINED.md and research-at-t-time-warner/08-primary-report-checks.md.'
    elif number==38:
        base(slide,'Comparison evidence and conditions for clearance','Matteo',ident,[49,46,7],backup=True)
        card(slide,'Comcast / NBCU','Prior integration with protections.\nReported fee results were not\nstatistically significant increases.\nNo isolated arbitration effect.',.85,2.1,5.55,2.8,body_size=22)
        card(slide,'Necessary questions','Usable rights and continued carriage?\nProtection after the historical horizon?\nPass-through to consumers?\nEfficiencies merger-specific?',6.85,2.1,5.55,2.8,color=PALE,body_size=22)
        text(slide,'“Payoffs are illustrative” is a modelling disclosure, not a condition that can fail in the market.',.9,5.4,11.5,.82,size=23,bold=True)
        text(slide,'Do not infer the court conducted an efficiency-versus-proven-harm balancing exercise.',.9,6.35,11.5,.5,size=21,color=RED)
        notes='Separates remedy requirements, model assumptions and consumer-welfare conditions. Earlier NBCU observations under protections cannot identify the effect of unrestricted integration or isolate arbitration. Two-part tariffs motivate a contracting counterfactual; they do not prove a practical equivalent contract existed. These are the conditions behind the explicit positive final position R15.'
    else:
        # Replace the obsolete section label without rewriting neighbouring runs.
        for shape in slide.shapes:
            frames=[shape.text_frame] if shape.has_text_frame else []
            if shape.has_table:frames += [c.text_frame for r in shape.table.rows for c in r.cells]
            for tf in frames:
                for p in tf.paragraphs:
                    for run in p.runs:
                        run.text=run.text.replace('Why the forecast failed','Why the forecast was disputed')
                        run.text=run.text.replace('A customer who leaves a rival may choose DIRECTV, another pay-TV provider, or no pay-TV service. Carlton used a larger outside-option share (20% versus 10%), leaving fewer people available for recapture.','Leavers may choose DIRECTV, another provider or no pay-TV service. The 20% versus 10% figures are outside-option assumptions used in allocation, not observed shares of blackout leavers or d itself.')
                        run.text=run.text.replace('With the same teaching elasticity','With the same teaching elasticity')
        notes=slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ''
        if number==24:
            for shape in slide.shapes:
                if shape.has_text_frame and shape.text.startswith('Lower recapture restores'):
                    shape.height=Inches(.65)
        if number==33:
            notes+='\n\nUNIT CORRECTION: The $1,324 / $821 measures are customer lifetime values, not monthly margins. Do not insert them directly into a monthly fee equation. A lower lifetime value does not supply the missing conversion or prove the joint defence forecast.'
        if number==20:
            notes+='\n\nRECHECKED EQUILIBRIA: Four pure Nash equilibria without a tie convention: Low with AA, AR, RA or RR. Only Low/AA and Low/RA are subgame perfect. Acceptance on a tie selects Low/AA. Do not call this a strict unique equilibrium or a 50/50 award.'
        if number==40:
            notes+='\n\nDIFFERENT MODEL: Here the 60/40 value is the solution of a continuous weighted Nash bargain with S=100, alpha=0.5 and b=20. It is NOT the High allocation or the equilibrium payoff in the discrete tree, whose offers are 10/90 and 30/70. With an arbitration rival fallback of 90, this zero-rival-fallback derivation does not apply unchanged.'
        # Refresh tiny printed total so no slide still says /49.
        for shape in list(slide.shapes):
            if shape.has_text_frame and re.fullmatch(r'\d+\s*/\s*49',shape.text.strip()):
                shape.text_frame.paragraphs[0].runs[0].text=ident
        # Visible warning for retained development material (not just a note).
        for shape in slide.shapes:
            if shape.has_text_frame and shape.top<Inches(.8) and shape.height<Inches(.7) and shape.text.strip():
                if shape.text.strip().isdigit():continue
                shape.text='BACKUP • '+shape.text.replace('Why the forecast failed','Why the forecast was disputed')
                break
    # Normalize unsupported renderer fonts in both retained shapes and tables.
    for element in slide._element.iter():
        if element.tag.endswith(('}latin','}ea','}cs')):
            old=element.get('typeface','')
            element.set('typeface',SERIF if old=='Georgia' else FONT)
    for shape in slide.shapes:
        frames=[shape.text_frame] if shape.has_text_frame else []
        if shape.has_table:frames += [c.text_frame for r in shape.table.rows for c in r.cells]
        for tf in frames:
            for p in tf.paragraphs:
                p.font.name=SERIF if p.font.name=='Georgia' else FONT
                for run in p.runs:run.font.name=SERIF if run.font.name=='Georgia' else FONT
    slide._element.set('show','0')
    slide.notes_slide.notes_text_frame.text='BACKUP / NOT IN TIMED MAIN SHOW\n\n'+notes+f'\n\nRECONCILIATION: Detailed content retained from teammate Draft 5 physical slide {number}. The active discrete game is 10/90, 30/70 with rejection 0/0,20/0,5/0 or arbitration 10/90. Sources and verified lecture locators: complete-pack/LECTURE-CONNECTIONS.md and source-index backups.'
    backups.append(slide)
    manifest.append({'id':ident,'draft5_slide':number,'hidden':True})

for n,(title,refs,rows) in enumerate([
    ('Sources: courts and the original expert report',[46,7,55],[('District court, 12 June 2018','Calibration, earlier transactions, arbitration and contracts.\nPreserved district-ocr.txt and legal/appendix-court-source-notes.md.'),('D.C. Circuit, 26 February 2019','Increased-leverage appeal; no consumer-savings balancing.\nOpinion pp. 33–34: $352m is AT&T saving, not consumers’.'),('Public Shapiro report and chapter','Turner 9% ≠ Suddenlink 9.4%; wholesale $0.76 ≠ retail $0.27.\nSee 08-primary-report-checks.md for original source locations.')]),
    ('Sources: chapter, chart and verified course notes',[49],[('Chapter and Figure 2','Carlton et al., Chapter 5 §§IV–V and technical appendix.\nAffiliate Revenue Index 2014=100; other basic cable excludes NBCU.'),('Verified course-note anchors','Backward induction §11.1, clean printed/viewer 111/115.\nMark-ups §2.2, 14/18; repeated games §12.1, 116/120.'),('Exact source and reading boundaries','complete-pack/LECTURE-CONNECTIONS.md: native/PDF locators.\nSources are retained research; no new external research conducted.')])
]):
    slide=prs.slides.add_slide(prs.slide_layouts[0]);ident=f'B{len(backups)+1:02}'
    base(slide,title,'Team',ident,refs,backup=True)
    for j,(head,body) in enumerate(rows):
        text(slide,head,.85,2.12+j*1.4,11.6,.47,size=23,bold=True)
        text(slide,body,.85,2.65+j*1.4,11.6,.75,size=20)
    slide._element.set('show','0')
    slide.notes_slide.notes_text_frame.text='BACKUP / SOURCE LOCATORS\n\n'+'\n\n'.join(f'[{i}] {SOURCES[i]["title"]}\n{SOURCES[i]["url"]}' for i in refs)+'\n\nFull source audit: research-at-t-time-warner and complete-pack/EVIDENCE-AND-VERIFICATION.md. The figure is the original source image, not reconstructed or digitised data. Clean PDF locators identify printed/viewer page starts, not a full-corpus reading claim.'
    backups.append(slide);manifest.append({'id':ident,'draft5_slide':None,'hidden':True})

# Reorder inside the original Draft 5 package and remove redundant slides safely.
kept=main+backups
by_part={s.part:el for s,el in zip(original,original_ids)}
for s,el in zip(list(prs.slides),list(prs.slides._sldIdLst)):by_part.setdefault(s.part,el)
for el in list(prs.slides._sldIdLst):prs.slides._sldIdLst.remove(el)
for s in kept:prs.slides._sldIdLst.append(by_part[s.part])
for s in original:
    if s not in kept:prs.part.drop_rel(by_part[s.part].rId)
prs.core_properties.title='AT&T / Time Warner — reconciled Draft 5'
prs.core_properties.subject='Team A6: reconciled main show with reviewed evidence and technical backups'
prs.core_properties.author='Joel Wat, Jack Rose, Ethan Gunasekharan, Siheon Lee, Matteo Hidajat'
prs.core_properties.comments='New reconciled copy. Teammate Draft 5 and reviewed v4 preserved. Common payoff grid follows Draft 5. Scripts/timing proposed, not rehearsed.'
prs.save(OUT)
for k,v in INPUTS.items():
    if sha256(Path(v['path']).read_bytes()).hexdigest()!=v['sha256']:raise AssertionError('Input changed: '+k)
for i,row in enumerate(manifest,1):row['physical']=i
seconds=sum(d['seconds'] for d in SPEC['main'])+SPEC['handover_seconds']
result={'output':str(OUT),'main_count':len(main),'hidden_backup_count':len(backups),'physical_count':len(kept),
        'timing_seconds':seconds,'reserve_seconds':900-seconds,'manifest':manifest,'text_fits':fits,
        'input_preservation':True,'visible_content':{d['id']:d for d in SPEC['main']}}
(HERE/'build-manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
# Every original teammate slide has an explicit destination or disposition.
lines=['# Draft 5 reconciliation','',
'Built a separately named deck from the actual Draft 5 package. The uploaded file and the reviewed v4 are unchanged. This reconciliation, its blueprint and the v6 deck supersede v4 for presentation construction; the earlier complete pack remains background theory and evidence, not the active payoff/timing specification.','',
'## Decisions','',
'- Adopt Draft 5’s common Jack/Ethan grid: Low (10,90), High (30,70), blackout (0,0)/(20,0)/(5,0), and assumed arbitration continuation (10,90). Proposer and payoff order are unchanged. Do not mix the earlier 50/60/55/45 teaching grid into the active trees or scripts.',
'- Arbitration gives Turner a tie after Low. Disclose acceptance-on-a-tie as a selection convention; without it a second SPE exists. No equal-split claim and no assertion that a baseball arbitrator divides profits.',
'- Repair Draft 5 notes on physical slides 28 and 34, which still described 55/45 payoffs and a threshold of 50 despite visible 20/5 values and a threshold of 10.',
'- Retain the five-speaker order and move the successive-mark-up explanation into Joel’s introduction, as in Draft 5. Preserve native editable trees and tables; normalize unsupported Georgia/Arial to installed Liberation Serif/Sans for stable export.',
'- Carry forward the reviewed distinction between legal outcome, observed affiliate-revenue outcomes and conditional policy judgment; add the explicit positive conclusion missing from Draft 5’s ending.',
'- Restore the actual original Figure 2; label the affiliate-revenue index precisely. Neither the chapter series nor NBCU comparisons identify an unrestricted merger effect or arbitration’s isolated effect.',
'- Correct outside-option shares versus conditional diversion; distinguish $1,324/$821 lifetime values from monthly contribution. Keep 9%, 9.4%, 4.8%, −$0.48 and −$0.52 source-specific rather than silently reconciling them.',
'- Rename “forecast failed” as disputed/rejected proof: the record does not identify the true causal retail effect. Clarify $352m is AT&T saving and that the courts did not perform a proven-harm-versus-efficiencies balancing calculation.',
'- Treat HBO/DISH as an uncovered scope example, not proof that protected Turner arbitration failed or a demonstrated recapture motive. Separate model disclosures from real-world remedy and welfare requirements.',
f'- Normal slide show: {len(main)} slides including title. {len(backups)} detailed backups are actually hidden in OOXML, including planning and professor questions. No development material automatically follows the conclusion.',
f'- Planning budget: {seconds//60}:{seconds%60:02}, including {SPEC["handover_seconds"]} seconds of handovers; {900-seconds} seconds reserve. This is not a measured rehearsal.','',
'## Every Draft 5 slide','', '| Original physical slide | Destination / decision |','|---|---|']
for n in range(1,50):
    use=[d['id'] for d in SPEC['main'] if n in d['draft5_sources']]
    use += [r['id']+' (hidden backup)' for r in manifest if r['hidden'] and r.get('draft5_slide')==n]
    desc='; '.join(use)
    if str(n) in SPEC['dispositions']:desc+='; '+SPEC['dispositions'][str(n)]
    if not desc:raise AssertionError('Unmapped input slide '+str(n))
    lines.append(f'| {n} | {desc.strip("; ")} |')
lines += ['', '## Files','',f'- New PPTX: `{OUT}`','- Main-show PDF: `render/'+OUT.stem+'.pdf`','- `reconciled-blueprint.json`: authoritative scripts, timing, provenance and resolution rules.','- `build-manifest.json`: physical/hidden-slide manifest and text-fit estimates.','- `verification.json`: actual read-back, model, preservation and rendering checks.','- `inputs.json` / `draft5-outline.json` / `reviewed-outline.json`: exact input identities and extracted content.','', '## Scope limits','', 'The team must approve the proposed scripts and rehearse without notes. Native diagrams/tables/text remain editable; the original source chart is intentionally a raster image. LibreOffice rendering is checked, not Microsoft PowerPoint or Keynote on the presentation machine. No external research, reference-repo rebuilding, commits or modifications to either input deck.']
(HERE/'RECONCILIATION.md').write_text('\n'.join(lines)+'\n')
(HERE/'SPEAKER-SCRIPTS.md').write_text('# Reconciled speaker scripts\n\nThe PPTX notes contain the same proposed scripts. Timings are budgets, not measurements.\n\n'+'\n\n'.join(f"## {d['id']} — {d['speaker']} — {d['seconds']} seconds\n\n{d['title']}\n\n{d['script']}" for d in SPEC['main']))
print(json.dumps({k:v for k,v in result.items() if k not in ['manifest','text_fits','visible_content']},indent=2))
print('TEXT FIT FAILURES',json.dumps([f for f in fits if not f['fits']],ensure_ascii=False))
