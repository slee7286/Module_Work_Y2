"""Polish only the existing seven-slide Siheon deck; all math is compiled LaTeX."""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal
from collections import Counter
from io import BytesIO
import json,re
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from PIL import Image
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ASSETS=HERE/'assets';PROJECT=HERE.parent.parent
SOURCE=PROJECT/'Siheon-Final - 7 Slides.pptx';OUT=PROJECT/'Siheon-Final - Polished.pptx'
protected=[SOURCE,PROJECT/'Siheon-Final.pptx',PROJECT/'Ethan - Defendant Layout Experiment.pptx',PROJECT/'Group Work/A6 Comprehensive Development Deck - Compressed.pptx']
input_hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in protected}
p=Presentation(SOURCE);assert len(p.slides)==7
prior_notes=[s.notes_slide.notes_text_frame.text for s in p.slides];prior_ids=[s.slide_id for s in p.slides]
chart=next(sh.image.blob for sh in p.slides[3].shapes if sh.shape_type==13)
(ASSETS/'original-chapter-chart.png').write_bytes(chart)
EQ=json.loads((SUP/'equations.json').read_text());math_rows=[]
INK='14283B';TEAL='087B75';MUTED='536578';PALE='E9F4F0';CARD='F3F6F8';RULE='D9E2E8';BLUE='365D91';AMBER='98671E';WHITE='FFFFFF'
CURRENT=None
FRAME_MIN=json.loads((SUP/'font-frame-minima.json').read_text())

def text(s,v,x,y,w,h,size:float=19,bold=False,color=INK,font='Liberation Sans',align=None):
    # Reserve the actual rendered font extent, not just the nominal point size.
    h=max(h,FRAME_MIN.get(str(CURRENT)+'\n'+v,0))
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));sh.name=f's{CURRENT:02} copy '+v[:32]
    tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=0;tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(v.split('\n')):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.text=line;pa.font.name=font;pa.font.size=Pt(size);pa.font.bold=bold;pa.font.color.rgb=RGBColor.from_string(color);pa.space_before=pa.space_after=Pt(0);pa.line_spacing=1.08
        if align is not None:pa.alignment=align
    return sh

def rect(s,x,y,w,h,color):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color);sh.line.fill.background();return sh

def math(s,key,x,y,w,h,center=False):
    f=ASSETS/(key+'.png')
    with Image.open(f) as im:iw,ih=im.size
    k=min(w/iw,h/ih);aw=iw*k;ah=ih*k
    left=x+(w-aw)/2 if center else x;top=y+(h-ah)/2
    sh=s.shapes.add_picture(str(f),Inches(left),Inches(top),Inches(aw),Inches(ah));sh.name='LaTeX '+key
    sh._pic.nvPicPr.cNvPr.set('descr','LaTeX equation: '+EQ[key])
    math_rows.append({'slide':CURRENT,'key':key,'latex':EQ[key],'shape_id':sh.shape_id,'image_pixels':[iw,ih],'placed_inches':[left,top,aw,ah],'ppi':min(iw/aw,ih/ah)})
    return sh

def shell(s,index,title,subtitle,source):
    global CURRENT;CURRENT=index
    for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
    s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(WHITE)
    rect(s,0,0,13.333333,.075,TEAL)
    text(s,'AT&T / TIME WARNER',.70,.34,10,.22,10.5,True,MUTED)
    text(s,f'{index} / 7',11.90,.34,.72,.22,10.5,color=MUTED,align=PP_ALIGN.RIGHT)
    text(s,title,.70,.84,11.93,.62,32,font='Liberation Serif')
    text(s,subtitle,.70,1.54,11.93,.38,16.5,color=MUTED)
    rect(s,.70,1.99,11.93,.012,RULE)
    text(s,source,.70,7.15,11.93,.18,10,color=MUTED)

def takeaway(s,message):
    rect(s,.70,6.39,11.93,.56,PALE)
    text(s,message,.89,6.49,11.55,.36,19.5,True,TEAL)

scripts=[]
# 1 — distinguish valid mechanisms from empirically reliable point predictions.
s=p.slides[0];shell(s,1,'A mechanism is not a precise forecast','Uncertain inputs limit the precision of the predicted effect.','Chapter 5, IV.C–V and technical appendix. Full sources, definitions and qualifications in notes.')
text(s,'WHOLESALE FEE CHANNEL',.90,2.21,11.2,.24,12,True,TEAL)
math(s,'fee',.88,2.64,11.55,.84,True)
text(s,'Bargaining weight · contribution · departures · DIRECTV diversion',.90,3.57,11.3,.32,18,color=MUTED,align=PP_ALIGN.CENTER)
for x,title,body in [(.70,'The teaching models','Explain how incentives can change.\nTheir numerical payoffs are illustrative.'),(6.80,'DOJ / AT&T forecasts','Depend on disputed inputs.\nNeither is an observed merger effect.')]:
    rect(s,x,4.21,5.83,1.66,CARD);text(s,title,x+.23,4.43,5.35,.33,21,True,TEAL);text(s,body,x+.23,4.97,5.35,.62,18.5)
text(s,'Uncertainty weakens precision; it does not prove every forecast wrong.',.90,6.02,11.3,.26,14.5,color=MUTED)
takeaway(s,'Check the inputs before judging the size of the effect.')
scripts.append('The models Joel, Jack and Ethan introduced explain mechanisms, not calibrated case-specific point predictions. The DOJ and AT&T forecasts also depend on disputed inputs. The factors in this wholesale-fee expression multiply, so input uncertainty can compound. That does not prove either forecast wrong, and we have not estimated a statistical variance. First check what each number actually measures.')
# 2 — four input cards, with explicit roles rather than a dense comparison table.
s=p.slides[1];shell(s,2,'The numbers measure different things','Assumptions, historical benchmarks and lifetime values are not interchangeable.','Chapter 5, IV.C and appendix; retained primary-report checks. Exact source distinctions remain in notes.')
for x,y,key,title in [(.70,2.20,'alpha','Bargaining weight'),(6.80,2.20,'departures','Blackout departures'),(.70,4.20,'diversion','Diversion to DIRECTV'),(6.80,4.20,'contribution','Recapture contribution')]:
    rect(s,x,y,5.83,1.83,CARD);math(s,key,x+.17,y+.14,.43,.34);text(s,title,x+.76,y+.15,4.8,.31,19,True)
text(s,'50%',.98,2.80,2.2,.51,34,True,BLUE);text(s,'71%',3.55,2.80,2.1,.51,34,True,AMBER)
text(s,'Assumed weight',.98,3.49,2.15,.40,15.5);text(s,'Conditional net-benefit\nthreshold',3.55,3.43,2.35,.52,14.5)
for x,value,label,color in [(7.06,'9%','Turner model',BLUE),(8.94,'9.4%','Historical\nbenchmark',MUTED),(10.85,'4.8%','Trend-corrected\nbenchmark',TEAL)]:
    text(s,value,x,2.82,1.65,.49,31.5,True,color);text(s,label,x,3.49,1.65,.43,13.5)
text(s,'10%',.98,4.79,2.2,.51,34,True,BLUE);text(s,'20%',3.55,4.79,2.1,.51,34,True,BLUE)
text(s,'Outside-pay-TV assumptions—not the\nDIRECTV diversion rate.',.98,5.46,5.18,.46,15.5)
text(s,'$1,324',7.06,4.80,2.5,.50,32,True,BLUE);text(s,'$821',9.98,4.80,2.25,.50,32,True,TEAL)
text(s,'Customer lifetime values—not monthly\ncontribution. A horizon conversion is needed.',7.06,5.46,5.20,.46,15.5)
text(s,'The 9.4% and 4.8% figures concern the Suddenlink–Viacom benchmark, not observed Turner departures.',.90,6.11,11.3,.22,12.7,color=MUTED)
takeaway(s,'Match the definition, population and time horizon before substituting numbers.')
scripts.append('Read the labels as carefully as the figures. Fifty percent is an assumed bargaining weight; seventy-one percent is a conditional threshold, not an estimated replacement. Nine percent is the Turner model input. Nine-point-four and four-point-eight concern a historical Suddenlink–Viacom benchmark and its trend correction. Ten and twenty percent are outside-pay-TV assumptions, not DIRECTV diversion. The dollar figures are lifetime values, not monthly contribution.')
# 3 — exact ratio plus three genuinely typeset sensitivity examples.
s=p.slides[2];shell(s,3,'Input changes can compound','Illustrative sensitivity—not estimated replacement inputs.','Algebra follows the source fee expression. Matched definitions, a positive baseline increment and fixed other terms are required.')
text(s,'EXACT RELATIVE CHANGE',.90,2.17,11.2,.23,12,True,TEAL)
math(s,'ratio',.88,2.43,11.55,.88,True)
for x,title in [(.70,'Bargaining weight'),(4.75,'Monthly contribution'),(8.80,'Departures and diversion')]:
    rect(s,x,3.48,3.83,2.53,CARD);text(s,title,x+.20,3.69,3.43,.33,18,True)
math(s,'alpha_change',.90,4.16,3.43,.43,True);math(s,'alpha_multiplier',.90,4.68,3.43,.57,True)
text(s,'40% lower',.90,5.42,3.43,.43,27,True,TEAL,align=PP_ALIGN.CENTER)
math(s,'margin_change',4.95,4.16,3.43,.43,True);math(s,'margin_multiplier',4.95,4.68,3.43,.57,True)
text(s,'50% lower',4.95,5.42,3.43,.43,27,True,TEAL,align=PP_ALIGN.CENTER)
math(s,'loss_change',9.00,4.09,3.43,.36,True);math(s,'diversion_change',9.00,4.50,3.43,.36,True);math(s,'loss_multiplier',9.00,4.94,3.43,.53,True)
text(s,'Effects multiply',9.00,5.52,3.43,.33,20,True,TEAL,align=PP_ALIGN.CENTER)
text(s,'70% here is a teaching example; the previous slide’s 71% is a separate conditional threshold.',.90,6.11,11.3,.23,13.5,color=MUTED)
takeaway(s,'Sensitivity is not a confidence interval—or a realised price effect.')
scripts.append('The relative-change equation separates the effect of each factor. In the first example alpha rises from fifty to seventy percent, so its complement falls from one half to three tenths. The fee increment becomes sixty percent as large: forty percent lower. Halving matched monthly contribution halves the increment. Rescaling departures and diversion multiplies their two factors. These are conditional algebraic examples, not estimated uncertainty ranges. Seventy percent here is different from the source’s conditional seventy-one-percent threshold.')
# 4 — preserve the original source chart instead of inventing editable observations.
s=p.slides[3];shell(s,4,'Fee evidence calls for caution','Affiliate-revenue index · base year 2014 · original source figure','Original figure: SNL Kagan via Chapter 5. Authors worked for AT&T. Descriptive comparison, not a causal estimate.')
s.shapes.add_picture(str(ASSETS/'original-chapter-chart.png'),Inches(.64),Inches(2.12),width=Inches(7.22))
text(s,'Observed pattern',8.18,2.31,4.25,.33,20,True,TEAL)
text(s,'Turner rose through 2019,\nthen fell in 2020.',8.18,2.82,4.25,.66,20)
text(s,'Comparison: other basic cable,\nexcluding NBCU.',8.18,3.54,4.25,.44,14.5,color=MUTED)
text(s,'Why this is not proof',8.18,4.19,4.25,.33,20,True,TEAL)
text(s,'Contracts and access protection\nalso matter. We do not observe\nthe no-merger path.',8.18,4.68,4.25,.98,18)
rect(s,8.02,5.92,4.61,1.02,PALE)
text(s,'Revenue is not a household bill\nor a measured consumer saving.',8.21,6.07,4.20,.74,19,True,TEAL)
scripts.append('This is the original affiliate-revenue index, not a reconstruction from guessed data. Turner rises through twenty nineteen, then falls in twenty twenty. The comparison excludes NBCU. It is relevant descriptive evidence, but we observe the merger with existing contracts and access protection. We cannot separate weak underlying incentives from effective constraints or recover the no-merger path. Affiliate revenue is not a household bill or an identified consumer saving. The chapter authors worked for AT&T.')
# 5 — distinguish a change in price from a launch-price level.
s=p.slides[4];shell(s,5,'More access, but mixed price outcomes','Price, catalogue and eligibility are different dimensions of the outcome.','DIRECTV Now: April 2019 price announcement. HBO Max: May 2020 launch announcement. Full sources in notes.')
for x in [.70,6.80]:rect(s,x,2.20,5.83,3.82,CARD)
text(s,'PRICE CHANGE · APRIL 2019',.95,2.45,5.3,.25,12.5,True,MUTED);text(s,'DIRECTV Now',.95,2.93,5.3,.40,24,True)
text(s,'+$10',.95,3.45,5.3,.72,46,True,BLUE);text(s,'per month',.95,4.35,5.3,.32,18,color=MUTED)
text(s,'On existing base packages.',.95,4.98,5.3,.34,19)
text(s,'Observed increase—not a causal\nmerger estimate.',.95,5.46,5.3,.46,15.5)
text(s,'PRODUCT LAUNCH · MAY 2020',7.05,2.45,5.3,.25,12.5,True,MUTED);text(s,'HBO Max',7.05,2.93,5.3,.40,24,True)
text(s,'$14.99',7.05,3.45,5.3,.72,46,True,TEAL);text(s,'per month at launch',7.05,4.35,5.3,.32,18,color=MUTED)
text(s,'Expanded catalogue; no-extra-cost access for eligible existing HBO customers, including through rival providers.',7.05,4.94,5.22,.98,17.5)
text(s,'+$10 is a price change. $14.99 is a launch-price level—not an equivalent change.',.90,6.12,11.3,.23,13.5,color=MUTED)
takeaway(s,'Access can improve while some customers’ bills rise.')
scripts.append('The two large figures measure different things. DIRECTV Now raised the price of existing base packages by ten dollars a month in April twenty nineteen. HBO Max launched at fourteen ninety-nine in May twenty twenty, with expanded content and no-extra-cost access for eligible existing HBO customers, including some served through rival providers. That is a launch-price level, not a comparable increase or decrease. Access can improve while some bills rise; neither observation identifies the merger’s effect.')
# 6 — distinguish model savings from management's broader synergies.
s=p.slides[5];shell(s,6,'Company savings must reach consumers','Removing a markup can help—but pass-through is not automatic.','Trial model and AT&T 2019 disclosures. Different measures; full references and qualifications in notes.')
for x in [.70,6.80]:rect(s,x,2.20,5.83,2.30,CARD)
text(s,'TRIAL MODEL',.95,2.43,5.3,.25,12.5,True,MUTED);text(s,'$352m',.95,2.93,5.3,.70,44,True,BLUE);text(s,'Annual AT&T cost saving',.95,3.76,5.3,.33,20)
text(s,'Already counted in the net forecast.',.95,4.17,5.3,.25,14.5,color=MUTED)
text(s,'MANAGEMENT REPORT · 2019',7.05,2.43,5.3,.25,12.5,True,MUTED);text(s,'$700m',7.05,2.93,5.3,.70,44,True,TEAL);text(s,'Reported synergies',7.05,3.76,5.3,.33,20)
text(s,'Broader measure—not additive to $352m.',7.05,4.17,5.3,.25,14.5,color=MUTED)
text(s,'Lower marginal cost',.95,4.99,4.0,.36,22,True)
a=s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,Inches(5.22),Inches(5.02),Inches(.65),Inches(.30));a.fill.solid();a.fill.fore_color.rgb=RGBColor.from_string(TEAL);a.line.fill.background()
text(s,'Possible lower prices / more output',6.28,4.99,6.1,.36,22,True,TEAL)
text(s,'Fixed-cost savings can raise profit without changing the next pricing decision.',.95,5.69,11.3,.34,17.5,color=MUTED)
takeaway(s,'The test is whether savings reach consumers—not whether profits rise.')
scripts.append('The trial model credited AT&T with three hundred fifty-two million dollars in annual cost savings, already included in its net forecast. Management’s seven hundred million dollars of reported twenty nineteen synergies is a broader, different measure; do not add the two or treat the second as independent confirmation. Removing a marginal markup may encourage lower prices or more output. Fixed-cost savings can instead raise profit without changing prices. Consumer gains require genuine efficiencies to reach viewers.')
# 7 — exact amounts plus clearly labelled, independently calculated period changes.
s=p.slides[6];shell(s,7,'Spending rose; operating income fell','WarnerMedia · 2019 versus 2021 · $bn · one filing’s comparable series','AT&T 2021 comparative filing; 2022 transaction close. Percentages are calculated period changes—not estimated merger effects.')
changes={}
for x,title,old,new,color in [(.70,'Programming direct costs','13.949','15.286',TEAL),(6.80,'Operating income','10.498','7.239',BLUE)]:
    rect(s,x,2.20,5.83,2.88,CARD);text(s,title,x+.25,2.45,5.3,.36,21,True)
    for dx,year,value in [(.25,'2019',old),(3.08,'2021',new)]:
        text(s,year,x+dx,3.10,2.3,.25,14.5,True,MUTED);text(s,value,x+dx,3.54,2.35,.55,32,True,color)
    change=(Decimal(new)/Decimal(old)-1)*100;display=f'{change:+.1f}%'.replace('-','−');changes[title]={'2019':old,'2021':new,'percent_change':str(change),'display':display}
    text(s,display,x+.25,4.37,2.4,.44,27,True,color);text(s,'2019–2021 change',x+2.95,4.48,2.6,.25,14,color=MUTED)
text(s,'APRIL 2022',.95,5.42,2.0,.26,13.5,True,TEAL);text(s,'WarnerMedia combined with Discovery',3.20,5.35,9.0,.40,23,True)
text(s,'The original integrated ownership strategy did not last.',.95,6.00,11.3,.27,17,color=MUTED)
takeaway(s,'Business performance does not prove consumer benefit—or harm.')
scripts.append('From twenty nineteen to twenty twenty-one, WarnerMedia programming direct costs rose from thirteen-point-nine-four-nine to fifteen-point-two-eight-six billion dollars: a calculated increase of about nine-point-six percent. Operating income fell from ten-point-four-nine-eight to seven-point-two-three-nine billion: about thirty-one percent. These are two-year accounting changes, not estimated merger effects; spending is not a quality index. WarnerMedia combined with Discovery in April twenty twenty-two. Business performance does not establish consumer harm or benefit relative to no merger.')

# Prepend accurate current preparation; retain every original source note verbatim.
for i,s in enumerate(p.slides,1):
    used=[r for r in math_rows if r['slide']==i]
    eqblock='\n'.join(row['key']+': '+row['latex'] for row in used)
    head=f'CURRENT POLISHED SIHEON SECTION\nPresenter: Siheon\nPhysical position: {i} of 7\nStatus: Visible standalone speaker section\n\nCURRENT SUGGESTED SCRIPT\n{scripts[i-1]}\n'
    if used:head+='\nLATEX EQUATION SOURCES\n'+eqblock+'\nTypeset locally with strict KaTeX; 4x PNGs embedded for projection, matching vector SVGs retained in the asset directory.\n'
    if i==2:head+='\nNUMBER ROLES\n50% = 0.50 assumed weight, not measured. 71% is the chapter’s conditional net-consumer-benefit threshold with other assumptions held fixed (retained chapter footnote 19), not the slide 3 teaching assumption of 70%. 9% is the original Turner input; 9.4% and 4.8% are the Suddenlink–Viacom historical benchmark and corrected reading. 10% / 20% are outside-pay-TV allocation assumptions, not d. $1,324 / $821 are customer lifetime values, not monthly contribution. The complete joint defence worksheet is not available in retained sources.\n'
    if i==3:head+='\nMATH BOUNDARIES\nOther factors fixed in each example; ratios require a positive baseline fee increment. (1−0.70)/(1−0.50)=0.60, hence a 40% reduction, not 60%. Halving contribution gives 50% of the original increment. L and d scale jointly by lambda and eta. These are illustrative comparative statics, not observed changes, estimated uncertainty distributions, or confidence intervals.\n'
    if i==4:head+='\nSOURCE FIGURE PRESERVATION\nThe exact original 1191×810 source image is embedded without cropping or reconstructing its observations. Its solid Turner and dashed comparison series, axes, years, legend and source remain intact. Affiliate revenue is not a direct constant-quality per-subscriber price measure.\n'
    if i==7:head+='\nDERIVED FIGURES\n'+json.dumps(changes,ensure_ascii=False)+'\nBoth percentages equal 100×(2021/2019−1), rounded to one decimal. They are period changes, not annual growth rates, causal estimates or independent corroboration. Same-filing amounts remain exact.\n'
    s.notes_slide.notes_text_frame.text=head+'\nORIGINAL SOURCE PREPARATION AND REFERENCES — retained verbatim; prior numbering, ownership and script may be superseded\n'+prior_notes[i-1]
    s._element.attrib.pop('show',None)
p.core_properties.title='Siheon — polished seven-slide evidence and uncertainty section';p.core_properties.subject='Seven slides only; clearer numerical roles and LaTeX-generated equations.'
p.save(OUT)
manifest={'source':str(SOURCE),'output':str(OUT),'input_hashes':input_hashes,'source_slide_ids':prior_ids,'slides':len(p.slides),'equation_placements':math_rows,'equation_assets':str(ASSETS),'changes':changes,'source_chart_sha256':sha256(chart).hexdigest(),'prior_notes_sha256':[sha256(n.encode()).hexdigest() for n in prior_notes],'manifest':[{'physical':i,'slide_id':s.slide_id,'copy':[sh.text for sh in s.shapes if sh.has_text_frame and sh.text.strip()],'script':scripts[i-1]} for i,s in enumerate(p.slides,1)]}
(SUP/'build-manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
print(json.dumps({'output':str(OUT),'slides':len(p.slides),'equation_placements':len(math_rows),'minimum_equation_ppi':round(min(r['ppi'] for r in math_rows)),'source_chart_preserved':True,'protected_inputs_unchanged':all(sha256(Path(path).read_bytes()).hexdigest()==digest for path,digest in input_hashes.items())},indent=2))
