"""Editable PowerPoint figures. All geometry is in slide inches."""
import json
from pathlib import Path
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

BLUE, INK, MUTED, GRID = '164CB5', '102D53', '42607E', 'C7D7E8'
TEAL, TEAL_LT = '176B65', 'E6F3EF'
RUST, RUST_LT = 'A44136', 'F8ECE8'
ICE, PALE, WHITE = 'E8F1FC', 'F4F8FC', 'FFFFFF'
DATA = Path(__file__).resolve().parents[2] / 'final-presentation/support/numeric-checks.json'


class Art:
    def __init__(self, slide, rect, text):
        self.s, self.rect, self.text = slide, rect, text

    def t(self, value, x, y, w, *, h=.41, size=19, bold=False, color=INK, center=False, middle=False):
        self.text(self.s,value,x,y,w,h,points=size,color=color,bold=bold,
                  align=PP_ALIGN.CENTER if center else PP_ALIGN.LEFT,middle=middle,gap=2)

    def bar(self,x,y,w,h,color=BLUE):
        return self.rect(self.s,x,y,w,h,color)

    def line(self,x1,y1,x2,y2,*,color=BLUE,width=2,dash=False,arrow=False):
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),Inches(y1),Inches(x2),Inches(y2))
        c.line.color.rgb = RGBColor.from_string(color)
        c.line.width = Pt(width)
        if dash:
            c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        if arrow:
            tip = OxmlElement('a:tailEnd')
            tip.set('type','triangle')
            c.line._get_or_add_ln().append(tip)
        return c

    def dot(self,x,y,r=.070,*,color=BLUE):
        sh = self.s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(x-r), Inches(y-r), Inches(2*r), Inches(2*r))
        sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(color)
        sh.line.fill.background()
        return sh

    def box(self,label,x,y,w,h=.72,*,fill=ICE,color=INK,size=19):
        self.bar(x,y,w,h,fill)
        if label:
            self.t(label,x+.09,y+.015,w-.18,h=h-.03,size=size,bold=True,color=color,center=True,middle=True)

    def tag(self,label,x,y,w=3.9,*,color=MUTED):
        self.t(label,x,y,w,size=13,bold=True,color=color)


def gap(a):
    q = json.loads(DATA.read_text())
    base, obs = q['counterfactual'], q['exposed']['post']
    assert abs(obs-base-q['beta']) < 1e-10
    x, k = 3.77, .84
    a.tag('GOLDEN DAWN VOTE SHARE, SEPTEMBER 2015',.72,2.06,8)
    for val,label,y,color in [(base,'Estimated without arrivals',2.98,'7B9FC7'),(obs,'Observed with arrivals',4.38,BLUE)]:
        a.t(label,.72,y,2.9,h=.65,size=20,bold=True,middle=True)
        a.bar(x,y,val*k,.65,color)
        a.t(f'{val:.2f}%',x+val*k+.13,y+.105,1.33,size=26,bold=True)
    a.line(x,2.82,x,5.25,color=GRID,width=1)
    low,high=x+base*k,x+obs*k
    for xx in [low,high]:
        a.line(xx,5.28,xx,5.60,color=TEAL,width=2)
    a.line(low,5.44,high,5.44,color=TEAL)
    a.t(f'+{q["beta"]:.3f} pp',low-.25,5.78,high-low+.5,size=24,bold=True,color=TEAL,center=True)


def trends(a):
    a.tag('GOLDEN DAWN VOTE SHARE (%)',.72,2.02,5.7)
    q=json.loads(DATA.read_text())['graph']
    xs=[1.37,3.50,5.64]; y=lambda v: 5.59-(v-4)*.90
    for v in [4,5,6,7]:
        a.line(1.21,y(v),5.79,y(v),color=GRID,width=.75)
        a.t(str(v),.71,y(v)-.13,.34,size=14,color=MUTED)
    for exposed,c,lab in [(False,TEAL,'Comparison'),(True,BLUE,'Exposed')]:
        vals=[row['mean'] for row in q if row['exposed']==exposed and row['election']<3]
        for j in range(2):
            a.line(xs[j],y(vals[j]),xs[j+1],y(vals[j+1]),color=c,width=3)
        for x,v in zip(xs,vals):
            a.dot(x,y(v),color=c)
        a.t(lab,5.84,y(vals[-1])-.14,1.48,size=15,bold=True,color=c)
    for x,label in zip(xs,['May 2012','Jun 2012','Jan 2015']):
        a.t(label,x-.54,5.80,1.08,size=13,center=True,color=MUTED)
    a.line(7.47,2.04,7.47,6.32,color=GRID,width=1)
    a.tag('HYPOTHETICAL SEPTEMBER SHOCK',7.79,2.11,4.8,color=RUST)
    a.box('Coastal jobs fall',7.79,2.70,4.69,fill=RUST_LT,size=21)
    a.line(10.14,3.42,10.14,3.83,color=RUST,arrow=True)
    a.box('Golden Dawn gains\nin exposed ports',7.79,3.83,4.69,.94,fill=RUST_LT,size=20)
    a.t('The gap could widen anyway',7.80,5.15,4.64,size=23,bold=True,color=RUST)


def paths(a):
    x,y=3.10,2.13
    a.tag('ILLUSTRATIVE EXAMPLES',.72,1.99,4)
    a.t('Confounder',.72,2.79,2.20,size=22,bold=True)
    a.box('New ferry route',x,2.55,2.52,fill=RUST_LT)
    a.box('More arrivals',6.53,2.25,2.43,fill=ICE,size=18)
    a.box('Local jobs change',6.53,3.01,2.43,fill=RUST_LT,size=17)
    a.box('Vote share',10.21,3.01,2.32,fill=PALE)
    a.line(5.62,2.91,6.52,2.61,color=RUST,arrow=True)
    a.line(5.62,2.91,6.52,3.37,color=RUST,arrow=True)
    a.line(8.96,2.61,10.21,3.16,color=BLUE,arrow=True)
    a.line(8.96,3.37,10.21,3.37,color=RUST,arrow=True)
    a.line(.72,3.95,12.53,3.95,color=GRID,width=.9)
    for label,left,mid,right,y,c,f in [
        ('Mediator','Local arrivals','Port queues','Vote share',4.26,BLUE,ICE),
        ('Spillover','Local arrivals','Delays at other ports','Comparison vote share',5.53,TEAL,TEAL_LT),
    ]:
        a.t(label,.72,y+.13,2.2,size=22,bold=True)
        for msg,k,w in [(left,x,2.52),(mid,6.53,2.43),(right,10.21,2.32)]:
            a.box(msg,k,y,w,.79,fill=f,size=18)
        for l,r in [(5.62,6.53),(8.96,10.21)]:
            a.line(l,y+.40,r,y+.40,color=c,arrow=True)


def iv(a):
    a.tag('IV PATH',.72,2.09,2,color=BLUE)
    for msg,x,w in [('Distance to Turkey',.72,3.22),('Local arrivals',5.04,3.22),('Golden Dawn vote share',9.35,3.17)]:
        a.box(msg,x,2.54,w,.93,fill=ICE,size=19)
    a.line(3.94,3.00,5.04,3.00,arrow=True)
    a.line(8.26,3.00,9.35,3.00,arrow=True)
    a.t('First-stage F = 46.21',5.04,3.70,3.22,size=16,bold=True,color=BLUE,center=True)
    a.box('Coastal jobs shock',5.04,4.58,3.22,.82,fill=RUST_LT,color=RUST,size=19)
    a.line(2.33,3.47,2.33,4.99,color=RUST,dash=True)
    a.line(2.33,4.99,5.04,4.99,color=RUST,dash=True)
    a.t('Same coastline',2.55,4.55,2.15,size=16,bold=True,color=RUST)
    a.line(8.26,4.99,10.94,4.99,color=RUST)
    a.line(10.94,4.99,10.94,3.47,color=RUST,arrow=True)
    a.t('DiD   +2.079 pp',.72,5.95,3.80,size=24,bold=True)
    a.t('IV   +2.080 pp',5.04,5.95,3.8,size=24,bold=True)


def timeline(a):
    a.line(1.97,3.17,6.48,3.17,width=3)
    a.line(6.48,3.17,11.00,3.17,dash=True,color=MUTED,width=2)
    for x,date,caption,color in [(1.97,'January 2015','Before the surge',BLUE),(6.48,'September 2015','During the surge',BLUE),(11,'Later elections','Outside the study',MUTED)]:
        a.dot(x,3.17,.105,color=color)
        a.t(date,x-1.48,2.52,2.96,size=21,bold=True,center=True,color=color)
        a.t(caption,x-1.54,3.51,3.08,size=15,center=True,color=color)
    a.line(6.48,3.94,6.48,4.68,color=MUTED)
    a.line(4.55,4.68,8.42,4.68,color=MUTED)
    for x,msg in [(4.55,'Switching parties'),(8.42,'Mobilisation')]:
        a.line(x,4.68,x,4.99,color=MUTED,arrow=True)
        a.box(msg,x-1.56,4.99,3.12,.80)
    a.t('Ballot totals cannot separate the two',3.84,6.15,5.3,size=18,center=True,color=MUTED)


def forest(a):
    specs=[('Baseline DiD',2.079,.351),('With local trends',2.112,.674),('Lagged-vote placebo',-.040,.392)]
    x=lambda v: 4.02+(v+1)*1.54
    a.tag('Approx. 95% intervals',4.05,2.04,5.80)
    for j,v in enumerate(range(-1,5)):
        a.line(x(v),2.76,x(v),5.78,color=MUTED if v==0 else GRID,width=1.2 if v==0 else .65,dash=v==0)
        a.t(str(v),x(v)-.12,5.86,.24,size=14,center=True,color=MUTED)
    for j,(name,b,se) in enumerate(specs):
        y=3.17+j*1.02; c=BLUE if j<2 else TEAL
        a.t(name,.72,y-.16,3.2,size=20,bold=True)
        lo,hi=b-1.96*se,b+1.96*se
        a.line(x(lo),y,x(hi),y,color=c,width=3)
        for val in [lo,hi]:
            a.line(x(val),y-.105,x(val),y+.105,color=c,width=2)
        a.dot(x(b),y,.093,color=c)
        a.t(f'{b:+.3f}'.replace('-','−'),11.84,y-.17,.76,size=15,bold=True,color=c)
    a.t('Change in vote share (percentage points)',4.24,6.28,6.90,size=16,center=True,color=MUTED)


def ferry(a):
    a.tag('ILLUSTRATIVE SURGE',.72,2.14,4)
    for msg,x,w in [('Safe reception',.72,2.85),('Register and assess',4.18,2.97),('Confirm a place',7.76,2.99)]:
        a.box(msg,x,2.66,w,.84)
    a.line(3.57,3.08,4.18,3.08,arrow=True)
    a.line(7.15,3.08,7.76,3.08,arrow=True)
    a.t('Shelter and triage',.75,3.69,2.80,size=15,color=MUTED,center=True)
    a.t('Asylum and care',4.20,3.69,2.93,size=15,color=MUTED,center=True)
    a.t('Staffed mainland beds',7.78,3.69,2.94,size=15,color=MUTED,center=True)
    a.line(9.26,4.00,9.26,4.45,color=MUTED,arrow=True)
    a.t('60 people ready to travel',.72,4.48,6.90,size=22,bold=True)
    a.bar(.72,5.04,7.87,.23,TEAL)
    a.bar(8.59,5.04,3.93,.23,'ADC6DE')
    a.t('40 take the ferry',.72,5.51,7.74,size=23,bold=True,color=TEAL)
    a.t('20 stay in safe reception',8.59,5.51,3.93,h=.72,size=20,bold=True)
    a.t('40 places confirmed',.72,6.04,7.74,size=16,color=MUTED)
    a.t('Book when places free up',8.59,6.04,3.93,size=16,color=MUTED)


def funds(a):
    a.box('EU and member states',4.63,2.07,4.10,.76,fill=TEAL_LT,color=TEAL,size=20)
    a.line(6.68,2.83,6.68,3.62,color=TEAL,arrow=True)
    a.t('Emergency funds, teams and places',6.90,3.05,5.4,size=17,bold=True,color=TEAL)
    a.box('Greece',4.63,3.62,4.10,.76,fill=ICE,size=22)
    a.line(6.68,4.38,6.68,4.93)
    a.t('Advance funds and send staff',7.00,4.53,4.85,size=17,bold=True,color=BLUE)
    a.line(3.07,4.93,10.28,4.93)
    for x,label,caption in [(3.07,'First-arrival ports','Run shelter and triage'),(10.28,'Mainland towns','Staff reception places')]:
        a.line(x,4.93,x,5.29,arrow=True)
        a.box(label,x-2.04,5.29,4.08,.75,fill=ICE,size=21)
        a.t(caption,x-2.04,6.20,4.08,center=True,size=17,color=MUTED)


def capacity(a):
    a.tag('BEFORE THE NEXT SURGE',.72,2.06,5.1,color=BLUE)
    a.tag('FOR PEOPLE WHO STAY',9.16,2.06,3.4,color=TEAL)
    for j,(who,what) in enumerate([('Municipalities','Train reserve teams'),('Greece','Contract ferries and beds'),('EU members','Commit funds and places')]):
        y=2.70+j*1.03
        a.t(who,.72,y+.13,2.7,size=22,bold=True)
        a.box(what,3.33,y,4.05,.73,fill=ICE,size=19)
    a.bar(9.16,2.70,3.35,2.79,TEAL_LT)
    a.t('Housing and school access',9.36,3.08,2.95,h=.83,size=23,bold=True,color=TEAL)
    a.t('Fund the towns where people settle',9.36,4.32,2.95,h=.72,size=18)
    a.line(7.38,5.13,8.30,5.13,color=TEAL)
    a.line(8.30,5.13,8.30,4.10,color=TEAL)
    a.line(8.30,4.10,9.16,4.10,color=TEAL,arrow=True)


def evaluate(a):
    a.box('Island port',1.00,2.30,4.09,.75,fill=ICE,size=22)
    a.box('Receiving town',8.21,2.30,4.09,.75,fill=TEAL_LT,color=TEAL,size=22)
    a.line(5.09,2.67,8.21,2.67,arrow=True)
    a.t('Waits and access to care',1.00,3.32,4.09,size=18,center=True)
    a.t('Occupancy and access to care',8.21,3.32,4.09,size=18,center=True)
    a.line(.72,4.08,12.52,4.08,color=GRID,width=1)
    a.tag('PHASE IN EXTRA SUPPORT',.72,4.38,4,color=BLUE)
    a.bar(7.07,4.88,3.15,1.15,PALE)
    for j,(label,x,c) in enumerate([('Early support',7.07,BLUE),('Later support',10.22,TEAL)]):
        y=5.17+j*.66
        a.t(label,.72,y-.11,2.52,size=18,bold=True,color=c)
        a.line(3.55,y,12.51,y,color=GRID,width=1.4)
        a.line(x,y,12.51,y,color=c,width=3,arrow=True)
        a.dot(x,y,color=c)
    a.t('Check pre-trends',3.55,6.27,3.04,size=16,color=MUTED)
    a.t('Compare outcomes',7.07,6.27,3.15,size=16,color=MUTED,center=True)


def cancel(a):
    a.box('Ferry cancelled',.72,2.48,3.31,.86,fill=RUST_LT,color=RUST,size=22)
    a.box('Open reserve shelter',5.01,2.48,3.28,.86,fill=ICE,size=20)
    a.box('Recheck places',9.29,2.48,3.23,.86,fill=ICE,size=21)
    a.line(4.03,2.91,5.01,2.91,arrow=True)
    a.line(8.29,2.91,9.29,2.91,arrow=True)
    a.line(10.91,3.34,10.91,4.70,color=TEAL,arrow=True)
    a.t('Beds available',11.10,3.79,1.48,h=.66,size=15,color=TEAL,bold=True)
    a.box('Rebook the ferry',9.29,4.70,3.23,.86,fill=TEAL_LT,color=TEAL,size=21)
    a.line(9.29,3.18,8.83,3.18,color=RUST)
    a.line(8.83,3.18,8.83,4.38,color=RUST)
    a.line(8.83,4.38,6.65,4.38,color=RUST)
    a.line(6.65,4.38,6.65,3.34,color=RUST,arrow=True)
    a.t('Still full: keep shelter open',5.82,4.66,3.19,h=.68,size=16,color=RUST,bold=True)


VISUALS = {f.__name__:f for f in [gap,trends,paths,iv,timeline,forest,ferry,funds,capacity,evaluate,cancel]}
