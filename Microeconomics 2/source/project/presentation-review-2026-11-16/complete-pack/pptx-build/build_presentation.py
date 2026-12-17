"""Build the reviewed presentation as a new editable PowerPoint.

Inputs are read-only. Native shapes/text/tables are used except the original chart.
"""
from pathlib import Path
from hashlib import sha256
import json
import math
import re
import subprocess

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BUILD = Path(__file__).resolve().parent
PACK = BUILD.parent
ROOT = PACK.parent.parent
BLUEPRINT = json.loads((PACK/'support/deck-blueprint.json').read_text())
MODELS = json.loads((PACK.parent/'support/model-checks.json').read_text())
SOURCES = {s['id']: s for s in json.loads((PACK.parent/'support/sources-ledger.json').read_text())['sources']}
OUT = ROOT/'Group Work/A6-talk-v4-reviewed-2026-11-16.pptx'
ORIGINAL = ROOT/'Group Work/A6-talk-v3-2026-11-16.pptx'
FIGURE = ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png'

BG = 'FCFBF7'; INK = '1B2833'; MUTED = '59636D'; RULE = 'D7DCD9'
BLUE = '245C7B'; ORANGE = 'B65F32'; GREEN = '256C54'; PALE = 'E8F0EA'; LIGHT = 'F0F1EC'
FONT = 'Liberation Sans'; SERIF = 'Liberation Serif'
W, H = 13.333333, 7.5

for label, query in [('regular', 'Liberation Sans'), ('bold', 'Liberation Sans:style=Bold')]:
    fontpath = subprocess.check_output(['fc-match', '-f', '%{file}', query], text=True).strip()
    pdfmetrics.registerFont(TTFont(label, fontpath))

prs = Presentation()
prs.slide_width = Inches(W); prs.slide_height = Inches(H)
prs.core_properties.title = 'AT&T / Time Warner: bargaining, arbitration and the outcome'
prs.core_properties.subject = 'Microeconomics II group presentation — reviewed reconstruction'
prs.core_properties.author = 'Joel, Jack, Ethan, Siheon and Matteo'
prs.core_properties.comments = 'Reconstructed from the complete reviewed document pack. Original v3 preserved.'
manifest = []; fits = []


def rgb(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, w, h, fill=None, line=None, lw: float = 1, radius=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        shape.fill.solid(); shape.fill.fore_color.rgb = rgb(fill)
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = rgb(line); shape.line.width = Pt(lw)
    else:
        shape.line.fill.background()
    return shape


def line(slide, x1, y1, x2, y2, color=RULE, width=1.3):
    shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    shape.line.color.rgb = rgb(color); shape.line.width = Pt(width)
    return shape


def wrapped_lines(value, width_pts, size, bold=False):
    count = 0
    for hard in value.split('\n'):
        tokens = hard.split()
        if not tokens:
            count += 1; continue
        current = ''
        for word in tokens:
            trial = (current + ' ' + word).strip()
            if current and pdfmetrics.stringWidth(trial, 'bold' if bold else 'regular', size) > width_pts:
                count += 1; current = word
            else:
                current = trial
        count += 1
    return count


def txt(slide, value, x, y, w, h, size: float = 24, color=INK, bold=False, align=None, font=FONT, underline=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear(); frame.word_wrap = True; frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = frame.margin_right = Inches(0.015)
    frame.margin_top = frame.margin_bottom = Inches(0.015)
    frame.vertical_anchor = MSO_ANCHOR.TOP
    for n, value_line in enumerate(value.split('\n')):
        para = frame.paragraphs[0] if n == 0 else frame.add_paragraph()
        para.text = value_line
        para.font.name = font; para.font.size = Pt(size); para.font.bold = bold
        para.font.color.rgb = rgb(color); para.font.underline = underline
        para.space_after = Pt(0); para.space_before = Pt(0); para.line_spacing = 1.12
        if align is not None: para.alignment = align
    if font == FONT:
        count = wrapped_lines(value, w*72-3, size, bold)
        required = count*size*1.12 + 3
        fits.append({'slide': len(prs.slides), 'text': value, 'font_pt': size,
                     'required_pt_estimate': round(required, 1), 'height_pt': round(h*72, 1),
                     'fits': required <= h*72 + 2})
    return box


def centered(slide, value, x, y, w, h, **kwargs):
    return txt(slide, value, x, y, w, h, align=PP_ALIGN.CENTER, **kwargs)


def base(title, speaker, ident, refs=None, source_note='', hidden=False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = rgb(BG)
    if hidden: slide._element.set('show', '0')
    section = 'BACKUP' if hidden else 'MICROECONOMICS II'
    txt(slide, section, .58, .22, 6, .25, size=11, color=MUTED, bold=True)
    txt(slide, title, .58, .65, 12.15, .65, size=32, bold=True)
    line(slide, .6, 1.39, 12.73, 1.39, width=1)
    line(slide, .6, 6.98, 12.73, 6.98, width=1)
    label = source_note or ('Sources ' + ', '.join(f'[{i}]' for i in (refs or [])) if refs else 'Illustrative teaching model')
    txt(slide, label, .6, 7.08, 9.9, .22, size=10.5, color=MUTED)
    txt(slide, f'{speaker}  ·  {ident}', 10.8, 7.08, 1.95, .22, size=10.5, color=MUTED, align=PP_ALIGN.RIGHT)
    return slide


def note(slide, data, backup=False):
    refs = data.get('sources', [])
    speech = data.get('script', data.get('explanation', ''))
    parts = [('BACKUP / NOT IN TIMED MAIN SHOW' if backup else f"PROPOSED SCRIPT — {data['speaker']} — target {data['seconds']} seconds"), speech]
    if data.get('transition'): parts += ['TRANSITION', data['transition']]
    if data.get('lecture'): parts += ['COURSE ANCHORS', ', '.join(data['lecture']) + '; precise passages in LECTURE-CONNECTIONS.md']
    if data.get('source_locator'): parts += ['EVIDENCE LOCATORS', data['source_locator']]
    if refs:
        parts += ['SOURCES']
        for ident in refs:
            src = SOURCES[ident]; parts.append(f"[{ident}] {src['title']}\n{src['url']}")
    parts += ['STATUS', 'Teaching profit points are not empirical AT&T estimates. Scripts are proposed group preparation material. No notes/handheld devices in the assessed talk.']
    slide.notes_slide.notes_text_frame.text = '\n\n'.join(parts)


def record(slide, data, hidden=False, module=None):
    note(slide, data, backup=hidden)
    manifest.append({'physical': len(prs.slides), 'id': data['id'], 'title': data['title'], 'hidden': hidden,
                     'speaker': data.get('speaker'), 'seconds': data.get('seconds', 0), 'module': module,
                     'sources': data.get('sources', [])})


def headline(slide, value, y=1.65, color=INK, size=25):
    txt(slide, value, .75, y, 11.9, .85, size=size, color=color)


def tree(slide, fallback, responses, chosen, result_line, caution):
    root_x, root_y = 6.67, 2.18
    centered(slide, 'Rival offers', 5.2, 1.6, 2.94, .5, size=25, bold=True, color=ORANGE)
    for i, cx in enumerate((3.35, 10.0)):
        line(slide, root_x, root_y, cx, 3.0, GREEN if i == chosen else RULE, 3.8 if i == chosen else 2)
        rect(slide, (root_x+cx)/2-.6, 2.28, 1.2, .45, BG, None)
        centered(slide, 'Low' if i == 0 else 'High', (root_x+cx)/2-.6, 2.28, 1.2, .45, size=23, color=ORANGE)
        centered(slide, 'Turner replies', cx-1.4, 3.05, 2.8, .5, size=24, bold=True, color=BLUE)
        for j, (lx, action, payoff) in enumerate([(cx-1.65, 'A', (50,50) if i==0 else (60,40)),
                                                 (cx+1.65, 'R', fallback)]):
            best = responses[i] == action
            line(slide, cx, 3.57, lx, 4.6, GREEN if best else RULE, 3.4 if best else 1.7)
            rect(slide, (cx+lx)/2-.68, 3.88, 1.36, .45, BG, None)
            centered(slide, 'Accept' if action=='A' else 'Reject', (cx+lx)/2-.68, 3.88, 1.36, .45, size=22, color=GREEN if best else MUTED)
            selected = i==chosen and best
            if selected: rect(slide, lx-.91, 4.72, 1.82, .65, PALE, GREEN, 1.6)
            centered(slide, f'({payoff[0]}, {payoff[1]})', lx-.95, 4.82, 1.9, .5, size=28, bold=True)
    centered(slide, result_line, .7, 5.65, 12, .6, size=25, bold=True, color=GREEN)
    centered(slide, caution, .75, 6.3, 11.85, .55, size=17, color=MUTED)


def retail_grid(slide, x, costs, matrix, equilibrium):
    w, y = 5.75, 2.47
    centered(slide, f'Costs A = 2, B = {costs}', x, 1.75, w, .5, size=24, bold=True)
    widths = [1.35,2.2,2.2]; rh=.88
    headings = ['A price / B price','B = 8','B = 10']
    for col, (v,cw) in enumerate(zip(headings,widths)):
        xx=x+sum(widths[:col]); rect(slide,xx,y,cw,rh,LIGHT,None)
        centered(slide, v, xx+.07,y+.17,cw-.14,.6,size=17 if col==0 else 22,bold=True)
    for row in range(2):
        yy=y+(row+1)*rh
        rect(slide,x,yy,widths[0],rh,LIGHT,None)
        centered(slide,f'A = {8+row*2}',x+.08,yy+.22,widths[0]-.16,.5,size=22,bold=True)
        for col in range(2):
            xx=x+widths[0]+col*widths[1]
            pa,pb=8+2*row,8+2*col
            eq=(pa,pb)==equilibrium
            rect(slide,xx,yy,2.2,rh,PALE if eq else None,RULE,1)
            a,b=matrix[row][col]
            a_best=a>=max(matrix[r][col][0] for r in range(2))
            b_best=b>=max(matrix[row][c][1] for c in range(2))
            box=slide.shapes.add_textbox(Inches(xx+.1),Inches(yy+.2),Inches(2),Inches(.5))
            tf=box.text_frame;tf.margin_left=tf.margin_right=0
            p=tf.paragraphs[0];p.alignment=PP_ALIGN.CENTER
            for value,color,under in [('(',INK,False),(str(a),BLUE,a_best),(', ',INK,False),(str(b),ORANGE,b_best),(')',INK,False)]:
                r=p.add_run();r.text=value;r.font.name=FONT;r.font.size=Pt(27);r.font.color.rgb=rgb(color);r.font.underline=under;r.font.bold=eq
    centered(slide, f'Equilibrium prices: {equilibrium[0]}, {equilibrium[1]}',x,5.35,w,.6,size=25,color=GREEN,bold=True)


def rows(slide, values, start=1.7, step=1.18, label_width=3.3, size=24):
    for n,(label,value) in enumerate(values):
        yy=start+n*step
        txt(slide,label,.8,yy,label_width,.95,size=size,bold=True,color=BLUE)
        txt(slide,value,.95+label_width,yy,11.75-label_width,.95,size=size)
        if n<len(values)-1: line(slide,.8,yy+step-.18,12.5,yy+step-.18)


# Main slides are drawn explicitly rather than using repeated generic bullet panels.
for data in BLUEPRINT['slides']:
    ident=data['id']
    if ident=='T00':
        s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG)
        txt(s,'MICROECONOMICS II',.85,.75,10,.4,size=13,bold=True,color=MUTED)
        txt(s,'AT&T /\nTime Warner',.85,1.65,11.8,2.05,size=62,bold=True)
        txt(s,"Can vertical integration lower costs\nwithout raising rivals’ costs?",.9,4.15,11.5,1.3,size=31,color=BLUE)
        line(s,.9,6.3,12.4,6.3)
        txt(s,'Joel · Jack · Ethan · Siheon · Matteo',.9,6.52,11.6,.5,size=22)
        record(s,data);continue
    s=base(data['title'],data['speaker'],ident,data['sources'])
    if ident=='R01':
        # Ownership enclosure groups all depicted AT&T assets, not the rival.
        rect(s,.8,1.78,5.7,3.75,None,BLUE,1.7)
        txt(s,'Common owner after the merger',1,1.92,5.25,.5,size=19,color=BLUE,bold=True)
        centered(s,'Turner channels',1.65,2.58,4,.55,size=29,bold=True,color=BLUE)
        centered(s,'DIRECTV / U-verse',1.45,4.4,4.45,.65,size=27,bold=True,color=BLUE)
        centered(s,'Rival distributor',8.05,4.4,4.3,.65,size=27,bold=True,color=ORANGE)
        line(s,3.65,3.23,3.65,4.23,BLUE,2)
        txt(s,'Channels ↓ / ↑ Fee',1.65,3.62,4,.5,size=19,color=MUTED,align=PP_ALIGN.CENTER)
        line(s,5.65,3.0,10.15,4.22,ORANGE,2)
        txt(s,'Channels → / ← Fee',7.7,3.1,4.5,.5,size=19,color=MUTED)
        centered(s,'Households buy retail subscriptions',2.05,5.95,9.2,.5,size=27,bold=True)
        line(s,3.6,5.25,4.8,5.84,BLUE,2);line(s,10.1,5.25,8.5,5.84,ORANGE,2)
        centered(s,'Few large distributors; entry barriers alleged by DOJ. HBO is outside the highlighted model.',.8,6.53,11.8,.3,size=15,color=MUTED)
    elif ident=='R02':
        tree(s,(0,0),'AA',0,'Accept both → rival offers Low → (50,50)',
             'Illustrative profit units; order: Turner-side, rival. Zero is a normalisation, not measured blackout profit.')
    elif ident=='R03':
        tree(s,(55,0),'RA',1,'55 > 50: reject Low. 60 > 55: accept High. Rival chooses High.',
             'Illustrative net continuation payoff. The threat changes the agreement; no blackout occurs on the selected path.')
    elif ident=='R04':
        retail_grid(s,.67,2,MODELS['retail_baseline']['matrix'],(8,8))
        retail_grid(s,6.93,4,MODELS['retail_higher_rival_cost']['matrix'],(8,10))
        centered(s,'Simultaneous retail choices. Payoffs: (A profit, B profit); underlines mark best responses.',.8,6.13,11.75,.42,size=18,color=MUTED)
        centered(s,'A cost-pressure illustration—not an estimate of actual pass-through.',.8,6.6,11.75,.3,size=17,color=MUTED)
    elif ident=='R05':
        txt(s,'SEPARATE OWNERS',.8,1.75,4,.4,size=14,bold=True,color=MUTED)
        for label,value,x in [('Resource cost','4',1.0),('Wholesale','6',5.1),('Retail','9',9.3)]:
            txt(s,label,x,2.25,3,.5,size=24,color=MUTED)
            txt(s,value,x,2.8,1.5,.8,size=48,bold=True,color=BLUE)
        txt(s,'→',3.6,2.82,1,.7,size=38,color=MUTED);txt(s,'→',7.8,2.82,1,.7,size=38,color=MUTED)
        txt(s,'INTEGRATED OWNER',.8,4.0,4,.4,size=14,bold=True,color=MUTED)
        txt(s,'Resource cost 4',1,4.62,3.85,.7,size=31,bold=True)
        txt(s,'→',5.1,4.62,1,.7,size=35,color=GREEN)
        txt(s,'Retail 6',6.5,4.62,5,.7,size=31,bold=True,color=GREEN)
        txt(s,'Successive monopolies · elasticity 3 · linear wholesale price',.85,5.6,11.7,.45,size=18,color=MUTED)
        rect(s,.8,6.18,11.75,.57,PALE,None)
        txt(s,'Separate case forecast: average retail +$0.27 / subscriber / month vs no merger [55]',1,6.3,11.3,.36,size=19,bold=True)
    elif ident=='R06':
        stages=[('1','Impasse','Eligible distributor\ninvokes the option'),('2','Carriage continues','Turner remains\navailable throughout'),
                ('3','Final proposals','Each side submits\nits final offer'),('4','Binding choice','One offer selected;\npayment true-up')]
        for n,(number,title,desc) in enumerate(stages):
            x=.8+n*3.14
            txt(s,number,x,1.9,2.5,.8,size=43,color=GREEN,bold=True)
            txt(s,title,x,3.0,2.85,.95,size=25,bold=True)
            txt(s,desc,x,4.12,2.85,1.25,size=22)
            if n<3:txt(s,'→',x+2.68,2.13,.4,.6,size=29,color=MUTED)
        line(s,.8,5.7,12.5,5.7)
        txt(s,'One proposal—not an average, not an automatic 50/50 split.',.75,5.98,11.9,.5,size=24,color=GREEN)
        txt(s,'Historical seven-year offer; continued carriage is not a permanent price freeze.',.8,6.57,11.7,.35,size=17,color=MUTED)
    elif ident=='R07':
        tree(s,(45,45),'AA',0,'50 > 45: accept Low → rival chooses Low → (50,50)',
             'Assumed continuation after costs/delay. Equal outcome depends on the offer menu—not an arbitration rule.')
    elif ident=='R08':
        txt(s,'SMALLER RECAPTURE',.85,1.9,5.6,.45,size=15,bold=True,color=BLUE)
        txt(s,'Same blackout branch;\nless valuable to the owner',.85,2.55,5.6,1.2,size=27,bold=True)
        txt(s,'Rejection: (45,0)',.85,4.05,5.6,.65,size=33,color=BLUE,bold=True)
        txt(s,'Lower L̄, d or m',.85,4.9,5.6,.55,size=25)
        line(s,6.65,1.95,6.65,5.6)
        txt(s,'DIFFERENT INSTITUTION',7.1,1.9,5.45,.45,size=15,bold=True,color=GREEN)
        txt(s,'Continued carriage;\narbitration continuation',7.1,2.55,5.45,1.2,size=27,bold=True)
        txt(s,'Rejection: (45,45)',7.1,4.05,5.45,.65,size=33,color=GREEN,bold=True)
        txt(s,'A changed feasible option',7.1,4.9,5.45,.55,size=25)
        txt(s,'Chapter −$0.48; trial −$0.52: alternative model specifications, not observed savings or arbitration effects.',.85,6.05,11.7,.75,size=21,color=MUTED)
    elif ident=='R09':
        txt(s,'12 JUN 2018',.85,1.75,4,.4,size=17,bold=True,color=MUTED)
        txt(s,'Injunction denied',.85,2.27,5.3,.65,size=29,bold=True)
        txt(s,'26 FEB 2019',7.4,1.75,4,.4,size=17,bold=True,color=MUTED)
        txt(s,'Affirmed on appeal',7.4,2.27,5.1,.65,size=29,bold=True)
        txt(s,'→',6.18,2.23,1,.7,size=35,color=GREEN)
        txt(s,'The predicted leverage increase was not established\non the record the courts accepted.',.75,3.38,11.9,1.2,size=29)
        txt(s,'Disputed inputs   ·   Actual contracts   ·   Earlier-merger evidence',.85,4.85,11.7,.65,size=23,color=BLUE)
        txt(s,'DOJ rejected the offer as an agreed remedy; the binding option remained.',.85,5.67,11.7,.65,size=22)
        txt(s,'Not a finding of zero harm—or a balancing of proven benefits against proven harm.',.85,6.43,11.7,.4,size=18,color=MUTED)
    elif ident=='R10':
        centered(s,'Δwᵢ = (1 − α) × m × L̄ × dᵢ',.8,1.65,11.8,.8,size=37,bold=True,color=BLUE)
        centered(s,'Incremental wholesale fee: $ / rival subscriber / month',.8,2.53,11.8,.45,size=19,color=MUTED)
        columns=[('L̄','Departure loss','How many leave?'),('dᵢ','DIRECTV recapture','Where do they go?'),('m','Contribution','What is each worth?')]
        for n,(symbol,label,desc) in enumerate(columns):
            x=.9+n*4.08
            txt(s,symbol,x,3.25,3.75,.8,size=37,color=BLUE,bold=True)
            txt(s,label,x,4.15,3.75,.65,size=24,bold=True)
            txt(s,desc,x,4.92,3.75,.65,size=22)
        txt(s,'1 − α: bargaining transmission, not another subscriber count',.9,5.68,11.7,.45,size=22,color=GREEN,bold=True)
        txt(s,'Alternatives away from DIRECTV ↓ recapture; lower contribution ↓ value per arrival.',.9,6.37,11.7,.5,size=19)
    elif ident=='R11':
        # Native source image: no redrawn or guessed observations.
        im=Image.open(FIGURE); iw,ih=im.size
        width=7.25; height=width*ih/iw
        s.shapes.add_picture(str(FIGURE),Inches(.65),Inches(1.62),width=Inches(width),height=Inches(height))
        txt(s,'Index: 2014 = 100',8.45,1.8,4.1,.55,size=25,bold=True)
        txt(s,'Solid: Turner Networks',8.45,2.65,4.1,.55,size=22,color=BLUE)
        txt(s,'Dashed: other basic\ncable networks',8.45,3.28,4.1,.85,size=22,color=MUTED)
        txt(s,'Turner falls in 2020;\ncomparison rises.',8.45,4.35,4.1,1.0,size=23)
        txt(s,'Could reflect weaker leverage\nand/or effective protection.',8.45,5.5,4.1,1.05,size=21.5,color=GREEN)
        txt(s,'Comparison excludes NBCU. Protected transaction + existing contracts; descriptive, not a causal welfare estimate.',.8,6.62,11.9,.3,size=15,color=MUTED)
    elif ident=='R12':
        headline(s,'We favour credible, protected clearance—not a blanket presumption.',1.65,size=27)
        bars=[('Before',50,'Fallback (0,0)'),('Unprotected',60,'Fallback (55,0)'),('Protected example',50,'Assumed (45,45)')]
        for n,(label,share,fallback) in enumerate(bars):
            y=2.95+n*.91
            txt(s,label,.85,y,3.2,.6,size=23,bold=True)
            x=4.1;w=5.65
            rect(s,x,y,w*share/100,.56,BLUE,None);rect(s,x+w*share/100,y,w*(100-share)/100,.56,ORANGE,None)
            centered(s,str(share),x,y+.08,w*share/100,.43,size=22,color='FFFFFF',bold=True)
            centered(s,str(100-share),x+w*share/100,y+.08,w*(100-share)/100,.43,size=22,color='FFFFFF',bold=True)
            txt(s,fallback,10.0,y+.05,2.65,.6,size=18,color=MUTED)
        txt(s,'Turner-side',4.1,5.85,3.0,.45,size=20,color=BLUE,bold=True)
        txt(s,'Rival',7.25,5.85,2.5,.45,size=20,color=ORANGE,bold=True)
        txt(s,'Fixed total 100 is assumed. These are producer allocations—not awards or consumer surplus.',.85,6.43,11.8,.42,size=18,color=MUTED)
    elif ident=='R13':
        rows(s,[('Usable and binding','Can eligible rivals invoke and enforce the right?'),
                ('Meaningful benchmark','Would the award discipline the relevant fee?'),
                ('Coverage and duration','Does protection reach the relevant channels and renewals?')],start=1.85,step=1.28,label_width=3.5,size=24)
        txt(s,'Also required for consumers',.8,5.91,4.15,.45,size=20,bold=True,color=GREEN)
        txt(s,'Pass-through + genuinely additional efficiency',5.05,5.91,7.4,.65,size=24)
        txt(s,'Possible failure modes, not findings that these defects occurred. Historical offer: seven years.',.85,6.6,11.75,.27,size=15,color=MUTED)
    elif ident=='R14':
        for n,(label,desc) in enumerate([
            ('Change the game','A credible commitment can change the bargain.'),
            ('Test the prediction','Use actual contracts, calibration and market conditions.'),
            ('Judge consumers','Meaningful safeguards, real efficiency and pass-through.')]):
            y=1.9+n*1.45
            txt(s,label,.85,y,3.7,.7,size=27,bold=True,color=GREEN if n==0 else BLUE)
            txt(s,desc,4.7,y,7.8,1.15,size=27)
        txt(s,'Protected Comcast evidence is consistent—not conclusive, and not an AT&T treatment estimate.',.85,6.53,11.8,.4,size=17,color=MUTED)
    record(s,data)


# Complete readable backup, hidden from the timed main slideshow.
backups = {b['id']:b for b in BLUEPRINT['backups']}

def backup(ident,title,module,refs=None,extra_note=''):
    original=backups.get(module,{})
    data={'id':ident,'title':title,'sources':refs if refs is not None else original.get('sources',[]),
          'explanation':original.get('explanation','')+'\n\n'+extra_note}
    s=base(title,'Backup',ident,data['sources'],hidden=True)
    record(s,data,True,module)
    return s


for ident,key,title in [('B01a','pre_merger','Full strategies: before integration'),
                         ('B01b','post_merger','Full strategies: unprotected integration'),
                         ('B01c','arbitration','Full strategies: arbitration continuation'),
                         ('B01d','lower_recapture','Full strategies: lower recapture')]:
    g=MODELS['offer_games'][key]
    s=backup(ident,title,'B01')
    txt(s,'Turner plan = reply to Low, then High. A = accept; R = reject.',.85,1.7,11.8,.55,size=24)
    x=.85;y=2.6; widths=[2,2.55,2.55,2.55,2.55];rh=.85
    for c,label in enumerate(['Rival offers','AA','AR','RA','RR']):
        xx=x+sum(widths[:c]);rect(s,xx,y,widths[c],rh,LIGHT,None)
        centered(s,label,xx+.05,y+.2,widths[c]-.1,.55,size=23,bold=True)
    for r,label in enumerate(['Low','High']):
        yy=y+(r+1)*rh
        for c in range(5):
            xx=x+sum(widths[:c]); rect(s,xx,yy,widths[c],rh,LIGHT if c==0 else None,RULE,1)
            value=label if c==0 else str(tuple(g['complete_matrix'][r][c-1]))
            centered(s,value,xx+.05,yy+.2,widths[c]-.1,.55,size=24,bold=c==0)
    txt(s,'Pure Nash: '+ '; '.join(f'{a}/{b}' for a,b in g['pure_nash_equilibria']),.85,5.65,11.8,.6,size=23)
    txt(s,'Subgame-perfect: '+ '/'.join(g['unique_pure_spe'])+' → '+str(tuple(g['spe_payoff'])),.85,6.35,11.8,.45,size=24,bold=True,color=GREEN)

s=backup('B02a','Forecasts are not observations','B02')
rows(s,[('Original wholesale','+$0.76 / rival subscriber / month'),('Original retail','+$0.27 / subscriber / month overall'),
        ('Defence alternatives','Chapter −$0.48; trial −$0.52: distinct specifications')],start=1.85,step=1.25,label_width=3.4,size=24)
headline(s,'All relative to no merger. Neither alternative estimates arbitration’s effect.',6.08,size=23,color=GREEN)

s=backup('B02b','Inputs: preserve the definitions','B02')
rows(s,[('Departure','Turner 9% in original report; Viacom benchmark 9.4%; corrected benchmark 4.8%.'),
        ('Diversion','Outside-option shares are not conditional DIRECTV switching rates.'),
        ('Contribution','$1,324 / $821 are lifetime values—not monthly margins.'),
        ('Bargaining weight','71% is a conditional sensitivity threshold—not an estimated 70/30 split.')],start=1.7,step=1.19,label_width=2.75,size=22)

s=backup('B03','Test the protection, not its label','B03')
rows(s,[('Invocation','Eligibility, enforceability, cost and delay determine practical value.'),
        ('Benchmark','Poor comparisons can fail to recover an appropriate no-merger bargain.'),
        ('Coverage','Turner protection does not automatically cover HBO or every non-price concern.'),
        ('Horizon','Historical seven years; operative expiry and successor rights are not recovered.')],start=1.7,step=1.2,label_width=2.7,size=22)

s=backup('B04','Repeated bargaining: which future payoff?','B04')
headline(s,'Current payoff + discounted future value',1.85,size=31,color=BLUE)
rows(s,[('Restraint','Today’s opportunism can sacrifice future business.'),('Toughness','Today’s resistance can influence future terms or other counterparties.'),
        ('Required evidence','Monitoring, credible responses and the continuation gain/loss.')],start=3.05,step=1.04,label_width=3.15,size=23)

s=backup('B05','What the evidence can identify','B05')
rows(s,[('Protected package','Integration + access protection versus the no-merger counterfactual.'),
        ('Unprotected merger','A different outcome; not observed simply by removing a chart caption.'),
        ('Arbitration alone','Needs additional variation or a justified model to separate it.'),
        ('Later aftermath','Changed ownership and products are not the same unchanged experiment.')],start=1.7,step=1.2,label_width=3.35,size=22)

s=backup('B06a','Retail matrix: calculation and scope','B06')
for y,value in [(1.85,'qA = 13 − pA + 0.25pB'),(2.62,'qB = 13 − pB + 0.25pA'),(3.39,'Profit = (price − marginal cost) × quantity')]:
    txt(s,value,.9,y,11.7,.7,size=30,bold=True,color=BLUE)
headline(s,'A’s cost stays 2; B’s cost rises from 2 to 4. Prices available: 8 or 10.',4.5,size=25)
headline(s,'No Turner profit, own-distributor EDM or consumer-surplus estimate is included.',5.65,size=24,color=MUTED)

s=backup('B06b','Markup derivation and contracting alternative','B06')
rows(s,[('Demand','Q = K / p³; resource marginal cost = 4.'),('Markup rule','p = 1.5 × marginal cost in this illustration.'),
        ('Separate / integrated','Wholesale 6 → retail 9; integrated retail 6.'),('Two-part tariff','Per-unit price 4 + suitable fixed fee can align incentives in the restrictive model.')],start=1.7,step=1.18,label_width=3.4,size=23)

s=backup('B06c','Nash bargaining is a separate solution','B06')
headline(s,'Allocate gains above disagreement—not necessarily equal total profits.',1.75,size=27)
rows(s,[('Agreement total','100, held fixed.'),('Initial fallbacks','(0,0), equal weights → (50,50).'),
        ('Improved fallback','(20,0), equal weights → (60,40).')],start=2.95,step=1.0,label_width=3.3,size=25)
headline(s,'This fallback is 20—not the offer tree’s 55. Do not mix protocols.',6.15,size=24,color=GREEN)

s=backup('B07a','Course connections: incentives and strategy','B06',[56])
rows(s,[('Economic cost','§1.5–1.5.2: contribution and the best forgone alternative.'),
        ('Markups / contracts','§2.2 and §3.3.1: marginal incentives; two-part tariffs.'),
        ('Best responses','§8.1–8.7: unilateral deviations and retail Nash equilibrium.'),
        ('Credible continuation','§11.1–11.1.1: complete strategies and backward induction.')],start=1.7,step=1.19,label_width=3.7,size=22)
s.notes_slide.notes_text_frame.text += '\n\nFull locators: M03 T208–272; M05 T493–541; M09 T1157–1192; M21 T3324–3381; M23 T3522–3622; M25 T4179–4219. See LECTURE-CONNECTIONS.md for clean/FULL PDF printed/physical pages and scope.'

s=backup('B07b','Course connections: evidence and welfare','B06',[56,7])
rows(s,[('Repeated interaction','§12.1–12.7: future incentives can strengthen or constrain conduct.'),
        ('Counterfactuals','§5.1–5.6: observed changes are not intervention effects.'),
        ('Controls','§5.10.6–5.10.7: mediators, selection and interpretation.'),
        ('Welfare','§1.6 and §2.3: transfers, consumer surplus and total surplus.')],start=1.7,step=1.19,label_width=3.4,size=22)
s.notes_slide.notes_text_frame.text += '\n\nFormal Nash bargaining, arbitration equilibrium and specialised merger simulation are case extensions. Formal Note4 reputation is explicitly non-assessed. No claim that the lectures derive all the case machinery.'

used=sorted({i for d in manifest for i in d['sources']})
for page in range(math.ceil(len(used)/6)):
    refs=used[page*6:(page+1)*6]
    s=backup(f'B08{chr(97+page)}','Sources and precise locators','B06',refs)
    for j,ident in enumerate(refs):
        source=SOURCES[ident];y=1.7+j*.81
        txt(s,f'[{ident}]',.8,y,.68,.5,size=19,bold=True,color=BLUE)
        titles={7:'D.C. Circuit opinion (2019): pp.18–23,32–34.',41:'Shapiro (2021): pp.310–311,322–323,329.',46:'District opinion (2018): pp.41,119–120n.38,142,149–150.',
                49:'Assigned Chapter5: IV.C,Appendix,n.19,V.B.2.',50:'Ford (2017), Comcast/NBCU: pp.11–22.',52:'Government posttrial brief: p.25n.21.',
                54:'Defendants’ answer: p.5para.8.',55:'Original Shapiro report: printedpp.52n.202,60,68,128.',56:'Integrated Weeks1–5 notes: precise locators in companion.',57:'Carlton et al.(2022): Turner charts / Comcast regressions.'}
        txt(s,titles.get(ident,source['title']),1.6,y,10.9,.6,size=20)
    txt(s,'Full URLs are embedded in these speaker notes; citation IDs match the document pack.',.85,6.62,11.8,.3,size=15,color=MUTED)

# Backup slides carry the actual OOXML show=0 flag. The main show remains visible.

bad=[r for r in fits if not r['fits']]
(BUILD/'text-fit-estimates.json').write_text(json.dumps({'failures':bad,'all':fits},indent=2))
if bad:
    raise RuntimeError('Text may overflow; fix before saving: '+json.dumps(bad,ensure_ascii=False))
OUT.parent.mkdir(exist_ok=True)
prs.save(OUT)
receipt={'output':str(OUT),'main_slides':len(BLUEPRINT['slides']), 'backup_slides':len(prs.slides)-len(BLUEPRINT['slides']),
         'slides':manifest,'original_sha256':sha256(ORIGINAL.read_bytes()).hexdigest(),
         'blueprint_sha256':sha256((PACK/'support/deck-blueprint.json').read_bytes()).hexdigest(),
         'fonts':[FONT,SERIF],'text_fit_failures':bad,
         'time_budget_seconds':sum(d['seconds'] for d in BLUEPRINT['slides'])+BLUEPRINT['handovers_seconds']}
(BUILD/'build-manifest.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'main_slides':receipt['main_slides'],'backup_slides':receipt['backup_slides'],
                  'total_slides':len(prs.slides),'text_fit_failures':len(bad)},indent=2))
