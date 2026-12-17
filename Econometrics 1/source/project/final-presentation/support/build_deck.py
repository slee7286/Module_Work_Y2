from pathlib import Path
import json, re
from collections import Counter
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement
import pymupdf
from story import slides

here=Path(__file__).resolve().parent
out=here.parent
num=json.loads((here/'numeric-checks.json').read_text())
W,H=13.3333,7.5
bg, ink, muted, green, rust, blue, rule, tint, warm = ('F8F6EE','182A29','4A605D','23594E','9A3F25','245779','CBD8CE','E7EEE5','F5E7DE')
white='FFFFFF'
font, serif = 'Liberation Sans', 'Liberation Serif'
prs=Presentation(); prs.slide_width=Inches(W); prs.slide_height=Inches(H)
prs.core_properties.title='Waking up the Golden Dawn'; prs.core_properties.subject='Econometrics I · Group A6'; prs.core_properties.author='Econometrics I · Group A6'

def rgb(s): return RGBColor.from_string(s)
def rect(x,y,w,h,fill):
    sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb=rgb(fill); sh.line.fill.background(); return sh

def txt(s,x,y,w,h,size=23,colour=ink,bold=False,face=font,align=None,mid=False):
    sh=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=sh.text_frame
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    tf.word_wrap=True; tf.auto_size=MSO_AUTO_SIZE.NONE
    if mid: tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i, paragraph in enumerate(s.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=paragraph
        p.space_before=Pt(0); p.space_after=Pt(0); p.line_spacing=1.07
        if align is not None: p.alignment=align
        p.font.name=face; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=rgb(colour)
    return sh

def line(x,y,x2,y2,col=rule,width=1.2,arrow=False,dash=False):
    sh=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x),Inches(y),Inches(x2),Inches(y2))
    sh.line.color.rgb=rgb(col); sh.line.width=Pt(width)
    ln=sh.line._get_or_add_ln()
    if dash:
        e=OxmlElement('a:prstDash'); e.set('val','dash'); ln.insert(1,e)
    if arrow:
        end=OxmlElement('a:tailEnd'); end.set('type','triangle'); ln.append(end)
    return sh

def pill(x,y,w,h,s,fill=tint,size=19,c=ink):
    rect(x,y,w,h,fill); txt(s,x+.10,y+.02,w-.20,h-.04,size,c,True,align=PP_ALIGN.CENTER,mid=True)

def table(x,y,widths,rows,heights,focus=(),size=20):
    sh=slide.shapes.add_table(len(rows),len(widths), Inches(x),Inches(y),Inches(sum(widths)),Inches(sum(heights)))
    tb=sh.table; tb.first_row=False; tb.horz_banding=False
    for j,w in enumerate(widths): tb.columns[j].width=Inches(w)
    for i,row in enumerate(rows):
        tb.rows[i].height=Inches(heights[i]);
        for j,v in enumerate(row):
            cell=tb.cell(i,j); cell.fill.solid(); cell.fill.fore_color.rgb=rgb(green if i==0 else tint if i in focus else white)
            cell.margin_left=Inches(.15); cell.margin_top=cell.margin_bottom=Inches(.03); cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            p=cell.text_frame.paragraphs[0]; p.text=v; p.font.name=font; p.font.size=Pt(size if i else size-1); p.font.bold=i==0 or i in focus
            p.font.color.rgb=rgb(white if i==0 else ink)
    return sh

def eq(x,y,parts):
    sh=txt('',x,y,11.5,.71,28,green,False,serif); p=sh.text_frame.paragraphs[0]
    for s,sub in parts:
        r=p.add_run(); r.text=s
        if sub: r._r.get_or_add_rPr().set('baseline','-25000')

def heading(i,section,title,source):
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb=rgb(bg)
    rect(0,0,W,.09,green)
    txt(section,.68,.36,11,.31,13,green,True)
    txt(title,.68,.88,12.02,.84,36,ink,True,serif)
    line(.68,6.95,12.65,6.95)
    txt(source,.68,7.07,11.22,.27,11,muted)
    txt(f'{i:02}' if i<=10 else f'B{i-10}',11.95,7.04,.69,.30,12,green,True,align=PP_ALIGN.RIGHT)

def label(s,x,y,w): txt(s,x,y,w,.31,14,green,True)

def plot():
    x0,x1=1.39,8.03; top,bottom=2.23,6.10
    xs=[x0+.49, x0+2.32, x0+4.15,x0+5.98]
    yy=lambda v:bottom-(v-1)*(bottom-top)/10
    rect((xs[2]+xs[3])/2,top, x1-(xs[2]+xs[3])/2,bottom-top,tint)
    for v in [1,3,5,7,9,11]:
        y=yy(v); line(x0,y,x1,y); txt(str(v),.83,y-.13,.4,.28,13,muted,align=PP_ALIGN.RIGHT)
    for x,d in zip(xs,['May 2012','Jun 2012','Jan 2015','Sep 2015']):
        txt(d,x-.6,6.27,1.2,.31,14,muted,True,align=PP_ALIGN.CENTER)
    txt('Golden Dawn share of valid votes (%)',.94,1.79,6.4,.36,17,ink,True)
    for g,col in [(False,blue),(True,rust)]:
        vals=[r for r in num['graph'] if r['exposed']==g]; p=[]
        for x,r in zip(xs, vals):
            x+=.052 if g else -.052; y=yy(r['mean']); s=1.96*r['sem']; lo=yy(r['mean']-s); hi=yy(r['mean']+s)
            line(x,lo,x,hi,col,1.4); line(x-.07,lo,x+.07,lo,col,1.4); line(x-.07,hi,x+.07,hi,col,1.4); p.append((x,y))
        for (a,b),(c,d) in zip(p,p[1:]): line(a,b,c,d,col,2.0,dash=g)
        for a,b in p:
            sh=slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches(a-.045),Inches(b-.045),Inches(.09),Inches(.09)); sh.fill.solid(); sh.fill.fore_color.rgb=rgb(col); sh.line.fill.background()
    rect(8.63,2.22,3.98,3.83,white)
    label('SEPTEMBER 2015',8.88,2.47,3.35)
    txt('8.40%  Exposed',8.88,2.99,3.35,.55,28,rust,True)
    txt('5.66%  Comparison',8.88,3.58,3.45,.52,25,blue,True)
    line(8.89,4.26,12.28,4.26)
    txt('Whiskers: pointwise 95% intervals for group means.',8.88,4.55,3.36,1.0,20,muted)

doc=pymupdf.open(out.parent/'Article.pdf')
mapfile=here/'figure1a-map.png'
doc[2].get_pixmap(matrix=pymupdf.Matrix(4,4),clip=pymupdf.Rect(137,63.5,317,190.5),alpha=False).save(mapfile)

counter=0; manifest=[]
for i,(who,title,sec,source,cue,script) in enumerate(slides,1):
    slide=prs.slides.add_slide(prs.slide_layouts[6]); hidden=sec==0
    if hidden: slide._element.set('show','0')
    section={ 'Matteo':'01  /  THE CASE', 'Joel':'02  /  THE DESIGN', 'Ethan':'03  /  THE MUNICIPAL RESULTS','Jack':'04  /  THE INSTRUMENT','Siheon':'05  /  CRITIQUE & POLICY','Backup':'APPENDIX  /  Q&A ONLY'}[who]
    if i!=1: heading(i,section,title,source)
    if i==1:
        slide.background.fill.solid(); slide.background.fill.fore_color.rgb=rgb('153A35'); rect(.73,1.00,.58,.045,'BDCFAB')
        txt('ECONOMETRICS I   /   GROUP A6',.73,.50,11,.45,15,'D3E3CB',True)
        txt(title,.73,1.63,11.72,1.30,55,white,True,serif)
        txt('Did brief exposure to refugee arrivals change how Greek island municipalities voted?',.77,3.24,10.65,1.60,34,white)
        line(.77,6.59,12.58,6.59,'97B6A6')
        txt('Dinas, Matakos, Xefteris & Hangartner · Political Analysis (2019)',.77,6.83,11,.33,16,'D3E3CB')
    if i==2:
        slide.shapes.add_picture(str(mapfile),Inches(.76),Inches(1.91),width=Inches(5.73))
        label('A SHORT, UNEVEN SURGE',6.93,1.93,5.49)
        txt('Lesvos',6.94,2.36,5.32,.62,31,ink,True,serif)
        txt('Over 200,000 arrivals passed through between May and September 2015.',6.94,3.00,5.25,.89,22)
        txt('Lemnos',6.94,4.00,5.32,.61,31,ink,True,serif)
        txt('No arrivals over that window, in the same administrative region.',6.94,4.58,5.25,.81,22)
        rect(.75,6.26,11.83,.49,tint)
        for s,x,w in [('May & Jun 2012',.91,2.55),('Jan 2015',3.71,1.65),('Spring/summer arrivals',5.57,3.25),('Sep 2015',9.59,2.65)]: txt(s,x,6.35,w,.31,17,ink,True)
    if i==3:
        label('ILLUSTRATIVE EXAMPLE · GOLDEN DAWN VOTE SHARE',.78,1.92,11.72)
        table(.78,2.42,[3.87,2.0,2.0,3.92],[['Municipalities','Before','After','Change'],['Exposed','6%','9%','+3 pp'],['Comparison','5%','6%','+1 pp']],[.54,.70,.70],(1,),22)
        txt('3 − 1 = 2 percentage points',.83,4.72,11.70,.66,32,green,True,serif)
        txt('Counterfactual: exposed places would have reached 7% if they rose by the same one point as the comparison group.',.83,5.57,11.30,.78,23)
    if i==4:
        eq(.81,1.86,[('Vote share',False),('it',True),('  =  α',False),('i',True),('  +  λ',False),('t',True),('  +  β (Exposed',False),('i',True),(' × Post',False),('t',True),(')  +  ε',False),('it',True)])
        txt('Municipality baseline + common election swing + extra exposed change',.82,2.68,11.5,.43,19,muted)
        label('HYPOTHETICAL DIAGRAM',.82,3.44,11.5)
        pill(.84,3.88,2.43,.77,'Port characteristics'); pill(4.10,3.88,2.56,.77,'Local arrivals'); pill(9.91,4.48,2.45,.81,'Vote-share change')
        pill(4.10,5.07,2.95,.81,'Independent downturn',warm,17,rust)
        line(3.28,4.24,4.08,4.24,green,2,True); line(6.68,4.27,9.89,4.80,green,2,True)
        line(3.28,4.43,4.08,5.33,rust,2,True); line(7.08,5.52,9.88,5.00,rust,2,True)
        txt('Without arrivals, both groups must have the same average change.',.85,6.22,11.5,.42,20,ink,True)
    if i==5: plot()
    if i==6:
        label('THREE PRE-ELECTIONS TO SEPTEMBER 2015',.80,1.91,11.25)
        txt('+2.674 pp  −  +0.595 pp  ≈  +2.079 pp',.81,2.33,11.65,.63,31,green,True,serif)
        txt('Rise in exposed places minus rise in comparison places',.83,3.03,11.25,.36,17,muted)
        table(.81,3.61,[4.37,2.42,2.42,2.55],[['Table 1 · col. (1)','Published','Python check','Units'],['Exposure coefficient','2.079','2.079','pp'],['Municipality-clustered SE','0.351','0.351','pp'],['Observations / clusters','380 / 95','380 / 95','counts']],[.50,.55,.55,.55],(1,),19)
        txt('Approx. 95% interval: +1.39 to +2.77 pp',.82,6.13,11.40,.41,19,ink,True)
    if i==7:
        label('TWO-STAGE LEAST SQUARES',.82,1.91,11.2)
        for x,s in [(.84,'Logged distance\nto Turkish coast'),(4.94,'Predicted\nexposure'),(9.04,'Jan–Sep change\nin vote share')]: pill(x,2.46,3.39,1.19,s,tint,23)
        line(4.22,3.04,4.89,3.04,green,2.4,True); line(8.33,3.04,9.00,3.04,green,2.4,True)
        txt('First stage: −0.208\nF = 46.21',.85,4.34,5.25,1.04,26,green,True)
        txt('Published IV: +2.080 pp\nDistrict-clustered SE: 0.478 pp',6.53,4.34,6.02,1.10,26,green,True)
        txt('The first stage is about prediction, not whether distance is a valid instrument.',.85,6.18,11.75,.47,19,muted)
    if i==8:
        label('DISTANCE AND VOTING · PAPER FIGURE 4',.81,1.91,11.2)
        table(.81,2.41,[4.35,3.61,3.75],[['Period','Slope on log distance','Standard error'],['May 2012–Jan 2015','+0.048','0.181'],['Jan–Sep 2015','−0.433','0.110']],[.57,.70,.70],(2,),22)
        txt('Units: percentage points of vote-share change per log point of distance.',.84,4.61,11.65,.36,17,muted)
        txt('What else might distance predict in the same summer?',.84,5.38,11.58,.92,30,ink,True,serif)
    if i==9:
        label('INDEPENDENT SHOCK  /  THREAT TO IDENTIFICATION',.84,1.90,11.73)
        for x,s in [(.84,'Ports near Turkey'),(4.95,'Separate trade\ndownturn'),(9.09,'Protest voting')]: pill(x,2.38,3.29,.90,s,warm,20,rust)
        line(4.14,2.83,4.91,2.83,rust,2,True); line(8.25,2.83,9.05,2.83,rust,2,True)
        txt('DiD: a different untreated trend.     IV: a route from distance other than arrivals.',.85,3.55,11.54,.50,18,ink)
        label('POSSIBLE MEDIATOR  /  PART OF THE TOTAL EFFECT',.84,4.34,11.70)
        for x,s in [(.84,'Local arrivals'),(4.95,'Pressure on\nreception services'),(9.09,'Vote-share change')]: pill(x,4.84,3.29,.89,s,tint,19,green)
        line(4.14,5.29,4.91,5.29,green,2,True); line(8.25,5.29,9.05,5.29,green,2,True)
        txt('Both are hypothetical. The study does not identify individual motives.',.85,6.16,11.50,.47,18,muted)
    if i==10:
        for j,(n,h,b) in enumerate([('01','Fund reception capacity','Provide staff and services where arrivals concentrate.'),('02','Coordinate onward travel','Connect island registration with mainland and European reception.'),('03','Communicate and evaluate','Explain services; measure waiting times, safety and access.')]):
            y=2.02+j*1.18; line(.83,y,12.53,y); txt(n,.86,y+.22,.66,.47,18,green,True)
            txt(h,1.59,y+.17,4.82,.65,29,ink,True,serif); txt(b,6.48,y+.21,5.91,.71,21)
        rect(.83,5.80,11.70,.72,tint); txt('The study estimates an electoral effect. It did not test these policies.',1.01,5.98,11.39,.40,20,green,True)
    if i==11:
        table(.82,1.97,[5.87,2.50,3.32],[['Published specification','Estimate','Clustered SE'],['Baseline DiD (1)','2.079 pp','0.351 pp'],['Municipality trends (2)','2.112 pp','0.674 pp'],['Lagged-vote placebo (3)','−0.040 pp','0.392 pp'],['Townships (5) / (6)','2.272 / 2.193 pp','0.263 / 0.455 pp'],['Dose DiD (9) / (10)','0.604 / 0.600*','0.178 / 0.264*']],[.48,.56,.56,.56,.56,.56],(1,),18)
        txt('* Dose units: pp per additional arrival per resident. Table and prose differ; values shown are from Table 1.',.85,5.69,11.40,.88,19,muted)
    if i==12:
        for j,(a,b) in enumerate([('Pre-crisis placebo','Checks for earlier divergence; cannot see a new shock.'),('Nonresident voters','Same candidate lists, different direct exposure; groups may differ.'),('Restrict by distance','Tests sensitivity to distant controls; changes comparison sample.'),('Bootstrap and alternate specs','Check sensitivity of inference; do not validate assumptions.')]):
            y=2.06+j*1.08; line(.84,y,12.47,y); txt(a,.85,y+.18,4.10,.67,21,green,True); txt(b,5.05,y+.19,7.38,.68,21)
    if i==13:
        for j,(a,b) in enumerate([('Polls → municipality shares','Sum party votes and valid votes separately, then divide.'),('Figure 2: group means','12 exposed and 84 comparison aggregates, including a blank name.'),('Table 1: regression sample','Remove the unnamed aggregate: 95 municipalities × 4 elections.'),('Independent Python check','2.078789 pp; clustered SE 0.350644 pp (xtreg-style).')]):
            y=1.91+j*1.09; line(.84,y,12.47,y); txt(a,.85,y+.18,4.28,.72,21,green,True); txt(b,5.24,y+.19,7.2,.75,21)
        txt('This check is separate from A6’s assessed R submission.',.86,6.45,11.31,.37,18,muted)
    if i==14:
        txt('Dinas, Matakos, Xefteris & Hangartner (2019)',.82,2.03,11.9,.57,29,green,True,serif)
        txt('Political Analysis 27(2), 244–254. doi:10.1017/pan.2018.48',.82,2.80,11.64,.49,21)
        for j,(a,b) in enumerate([('Case and map','pp. 244–247; Figure 1A (CC BY-NC-SA 4.0)'),('DiD and trends','pp. 247–251; Figure 2 and Table 1; Supplement §S5.1'),('Distance and IV','pp. 251–252; Figure 4; Supplement §S5.2, Tables S3–S5')]):
            y=3.57+j*.85; line(.82,y,12.52,y); txt(a,.85,y+.17,3.70,.45,19,green,True); txt(b,4.50,y+.17,7.94,.48,19)
    start=counter; counter+=sec
    clock=lambda n:f'{n//60}:{n%60:02}'
    timing=f'{clock(start)}–{clock(counter)}' if sec else 'Backup / not timed'
    notes=f'{who} · {timing}\nCue: {cue}\n\n{script}\n\nSource: {source}'
    slide.notes_slide.notes_text_frame.text=notes
    manifest.append(dict(i=i,who=who,title=title,seconds=sec,time=timing,hidden=hidden,source=source,cue=cue,script=script))
assert counter==600 and Counter({w:sum(s[2] for s in slides if s[0]==w) for w in {s[0] for s in slides if s[2]}})==Counter(dict.fromkeys(['Matteo','Joel','Ethan','Jack','Siheon'],120))
prs.save(out/'A6-Econometrics-1-Final.pptx')
# Reopen the user-facing file rather than trusting the write. Export a private
# all-visible copy only for appendix previews, with its content otherwise unchanged.
rd=Presentation(out/'A6-Econometrics-1-Final.pptx')
for slide,d in zip(rd.slides,manifest,strict=True):
    assert (slide._element.get('show')=='0')==d['hidden']
    assert d['script'] in slide.notes_slide.notes_text_frame.text
    for sh in slide.shapes:
        assert sh.left>=0 and sh.top>=0 and sh.left+sh.width<=rd.slide_width+12 and sh.top+sh.height<=rd.slide_height+12
    d['native']=[sh.text for sh in slide.shapes if sh.has_text_frame and sh.text.strip()]
    if d['hidden']: del slide._element.attrib['show']
rd.save(here/'all-slides.pptx')
(here/'slide-map.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('Deck saved: 10 timed slides, 4 hidden appendix slides, 5 × 120 s.')
