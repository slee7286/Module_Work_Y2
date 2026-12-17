"""Add three worked-math slides and restore two technical slides to the visible show."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json,re
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ROOT=HERE.parent.parent
AUDIT=json.loads((SUP/'input-audit.json').read_text());SPEC=json.loads((SUP/'show-spec.json').read_text())['slides']
BASE=Path(AUDIT['current']['path']);OUT=ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Math Expanded.pptx'
p=Presentation(BASE);old=list(p.slides);byid={s.slide_id:s for s in old}
INK='14213D';TEAL='137C79';MUTED='596575';PALE='E5F2EF';LIGHT='F1F4F6';RULE='D9DFE7';WHITE='FFFFFF';RED='AB4C3B'

def text(s,value,x,y,w,h,size=22,bold=False,color=INK,serif=False):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(.015);tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(value.split('\n')):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.text=line;pa.font.name='Liberation Serif' if serif else 'Liberation Sans';pa.font.size=Pt(size);pa.font.bold=bold;pa.font.color.rgb=RGBColor.from_string(color);pa.space_before=pa.space_after=Pt(0);pa.line_spacing=1.05
    return sh

def eq(s,value,x,y,w,h,size=30,color=INK):
    sh=text(s,'',x,y,w,h,size,False,color,True);tf=sh.text_frame
    for i,line in enumerate(value.split('\n')):
        pa=tf.paragraphs[0] if i==0 else tf.add_paragraph();pa.font.name='Liberation Serif';pa.font.size=Pt(size);pa.font.color.rgb=RGBColor.from_string(color);pa.line_spacing=1.08
        for chunk in re.split(r'(_[A-Za-z]+)',line):
            r=pa.add_run();r.text=chunk[1:] if chunk.startswith('_') else chunk;r.font.name='Liberation Serif';r.font.size=Pt(size*.7 if chunk.startswith('_') else size);r.font.color.rgb=RGBColor.from_string(color)
            if chunk.startswith('_'):r._r.get_or_add_rPr().set('baseline','-22000')
    return sh

def rect(s,x,y,w,h,color):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color);sh.line.fill.background();return sh

def shell(s,title):
    for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
    s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(WHITE)
    text(s,'AT&T / TIME WARNER',.7,.34,11.93,.24,11,color=MUTED)
    text(s,title,.7,.87,11.93,.86,30,serif=True)
    rect(s,.7,1.79,11.93,.012,RULE);rect(s,.7,6.94,11.93,.012,RULE)
    text(s,'Illustrative algebra—not empirical calibration. Sources and qualifications in slide notes.',.7,7.04,11.93,.23,11,color=MUTED)

def takeaway(s,value):
    rect(s,.7,6.10,11.93,.70,PALE);text(s,value,.87,6.11,11.59,.66,19,True,TEAL)

def table(s,headers,rows,widths,y=2.85,heights=None,size=18):
    heights=heights or [.45]+[.72]*len(rows)
    sh=s.shapes.add_table(len(rows)+1,len(headers),Inches(.7),Inches(y),Inches(sum(widths)),Inches(sum(heights)));t=sh.table
    for c,w in zip(t.columns,widths):c.width=Inches(w)
    for ri,(row,data) in enumerate(zip(t.rows,[headers]+rows)):
        row.height=Inches(heights[ri])
        for ci,(cell,value) in enumerate(zip(row.cells,data)):
            cell.text=value;cell.margin_left=cell.margin_right=Inches(.11);cell.margin_top=cell.margin_bottom=Inches(.06);cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            cell.fill.solid();cell.fill.fore_color.rgb=RGBColor.from_string(INK if ri==0 else LIGHT if ci==0 else WHITE)
            for pa in cell.text_frame.paragraphs:
                pa.font.name='Liberation Sans';pa.font.size=Pt(size if ri else size-1);pa.font.bold=ri==0 or ci==0;pa.font.color.rgb=RGBColor.from_string(WHITE if ri==0 else INK);pa.space_before=pa.space_after=Pt(0);pa.line_spacing=1.05
    return sh

new=[];show=[];archived={};rowmap={}
for d in SPEC:
    if 'source_id' in d:
        s=byid[d['source_id']]
        if d.get('restored'):
            archived[s.slide_id]='\n'.join(sh.text if sh.has_text_frame else '\n'.join(' | '.join(c.text for c in r.cells) for r in sh.table.rows) if sh.has_table else '' for sh in s.shapes)
            shell(s,d['title'])
            if d['key']=='M13':
                eq(s,'Δw = (1 − α) m L d',.88,2.02,11.4,.58,31)
                table(s,['Input','Source-specific comparison / definition'],[
                    ['α · bargaining weight','0.50 was assumed; no measured replacement. The chapter’s 71% is a conditional sensitivity threshold.'],
                    ['L · departures','9%: Turner model input. 9.4%: Suddenlink benchmark. 4.8%: corrected benchmark—not observed Turner departures.'],
                    ['d · DIRECTV diversion','Conditional on relevant departures. The 10% / 20% outside-option assumptions are not d.'],
                    ['m · contribution','$1,324 / $821 are customer lifetime values—not monthly m. A documented conversion is needed.']
                ],[2.1,9.83],y=2.68,heights=[.42,.65,.80,.65,.65],size=18)
                takeaway(s,'Use matched benchmarks and monetary horizons. The complete joint defence worksheet is not available.')
            else:
                eq(s,'Accept is optimal: 10 ≥ b after Low; 30 ≥ b after High',.88,2.03,11.4,.58,26)
                table(s,['Regime','Continuation (T, R)','Turner’s comparisons','Selected result'],[
                    ['Before merger','(0, 0)','10 > 0; 30 > 0','Low, AA → (10,90)'],
                    ['Unprotected','(20, 0)','10 < 20 < 30','High, RA → (30,70)'],
                    ['Lower recapture','(5, 0)','10 > 5; 30 > 5','Low, AA → (10,90)'],
                    ['Arbitration','(10, 90)','10 = 10; 30 > 10','Low, AA on a tie;\nLow, RA also SPE']
                ],[2.05,2.45,3.45,3.98],y=2.78,heights=[.45,.61,.61,.61,.77],size=17)
                takeaway(s,'Arbitration changes both continuations. A tie rule selects Low, AA; Low, RA is also SPE without it.')
    else:
        s=p.slides.add_slide(p.slide_layouts[0]);new.append(s);shell(s,d['title']);kind=d['new_kind']
        if kind=='markup':
            eq(s,'Q(p) = K / p³;   π(p) = (p − c)Q(p)',.88,2.02,11.4,.6,31)
            eq(s,"Q + (p − c)Q′ = 0  ⇒  (p − c)/p = 1/3  ⇒  p*(c) = 3c/2",.88,2.91,11.4,.65,27)
            text(s,'Separate firms',.9,3.94,5.3,.4,23,True,TEAL)
            eq(s,'w* = 1.5 × 4 = 6\np_sep = 1.5 × 6 = 9',.9,4.56,5.3,1.13,31)
            text(s,'Integrated firm',7.0,3.94,5.3,.4,23,True,TEAL)
            eq(s,'p_int = 1.5 × 4 = 6',7.0,4.56,5.3,.66,31)
            text(s,'Resource cost stays 4.',7.0,5.32,5.3,.35,20)
            takeaway(s,'Same derived-demand elasticity; a suitable contract may also remove the distortion. Not a case estimate.')
        elif kind=='retail':
            eq(s,'q_B = 13 − p_B + 0.25p_A;   π_B = (p_B − w_B)q_B',.88,2.02,11.4,.6,29)
            text(s,'Hold A’s price at 8: B sells 7 units at price 8, or 5 units at price 10.',.88,2.87,11.4,.46,21)
            eq(s,'π_B(10) − π_B(8) = 5(10 − w_B) − 7(8 − w_B) = 2w_B − 6',.88,3.55,11.4,.6,27)
            eq(s,'At p_A = 10:  π_B(10) − π_B(8) = 2w_B − 5',.88,4.18,11.4,.3,18)
            text(s,'Input cost 2',.9,4.51,5.3,.4,23,True,TEAL)
            eq(s,'40 − 42 = −2  ⇒  choose 8',.9,5.08,5.3,.59,27)
            text(s,'Input cost 4',7.0,4.51,5.3,.4,23,True,TEAL)
            eq(s,'30 − 28 = +2  ⇒  choose 10',7.0,5.08,5.3,.59,27)
            takeaway(s,'The cost change flips B’s choice against either A price. A stays at 8: NE (8,8) → (8,10).')
        elif kind=='fee':
            eq(s,'Δw = (1 − α) m L d',.88,2.00,11.4,.57,31)
            eq(s,'Δw_new / Δw_old = [(1 − α_new)/(1 − α_old)]\n                           × (m_new/m_old) × (L_new/L_old) × (d_new/d_old)',.88,2.75,11.4,1.05,25)
            table(s,['Change only this input','Effect on the fee increment'],[
                ['α: 0.50 → 0.70','(1 − α): 0.50 → 0.30; multiplier = 0.60'],
                ['Comparable m is halved','Multiplier = 0.50, with α, L and d fixed'],
                ['L → λL and d → ηd','Multiplier = λη, with α and m fixed']
            ],[4.1,7.83],y=3.98,heights=[.43,.55,.55,.55],size=18)
            takeaway(s,'Algebraic sensitivity—not estimated inputs. Match horizons and definitions; require a positive baseline increment.')
    s._element.attrib.pop('show',None);show.append(s);rowmap[s.slide_id]=d
# Preserve all prior slides; only the chosen two hidden technical slides rejoin the show.
show_ids={s.slide_id for s in show};remaining=[s for s in old if s.slide_id not in show_ids]
for s in remaining:s._element.set('show','0')
order=show+remaining
by_part={s.part:e for s,e in zip(list(p.slides),list(p.slides._sldIdLst))}
for el in list(p.slides._sldIdLst):p.slides._sldIdLst.remove(el)
for s in order:p.slides._sldIdLst.append(by_part[s.part])
# Current scripts have explicit precedence; every prior note is preserved as historical preparation.
oldrows={r['slide_id']:r for r in AUDIT['current']['rows']};manifest=[]
for i,s in enumerate(p.slides,1):
    d=rowmap.get(s.slide_id);prior=oldrows.get(s.slide_id,{}).get('notes','')
    if d:
        header=f"CURRENT SHOW — speaker preparation only\nPresenter: {d['speaker']}\nInternal slide reference: {d['key']}\nCurrent physical position: {i}\nTarget: {d['seconds']} seconds — planning budget, not measured rehearsal\nStatus: Visible main show\n\nCURRENT SPOKEN SCRIPT\n{d['script']}\n"
        if d.get('new_kind'):
            header+='\nMATH / SOURCE BOUNDARIES\nDerived and independently checked in support/check_math.py. Invented teaching values, not empirical parameter estimates. Markup: current model specification §7 and lecture markup foundation. Retail: model specification §6, both original matrices. Fee: chapter technical appendix and model specification §8; matched units required. The 0.70 sensitivity example is not the conditional 71% chapter threshold. Nash bargaining and the discrete offer protocol remain separate.\n'
        if s.slide_id in archived:header+='\nPRIOR PROJECTED TEXT OF RESTORED SLIDE — ARCHIVED\n'+archived[s.slide_id]+'\n'
        s.notes_slide.notes_text_frame.text=header+'\nARCHIVED PREVIOUS PREPARATION — not the current timing or visibility instruction\n'+prior
    else:
        s.notes_slide.notes_text_frame.text=f'CURRENT STATUS: HIDDEN BACKUP\nCurrent physical position: {i}\n\nPRESERVED PREVIOUS NOTES\n'+prior
    title=(d.get('title') if d else None) or oldrows.get(s.slide_id,{}).get('title') or next((sh.text for sh in s.shapes if sh.has_text_frame and sh.text.strip()),'Archived slide')
    manifest.append({'physical':i,'slide_id':s.slide_id,'key':d['key'] if d else None,'visible':d is not None,'new':s in new,'restored':bool(d and d.get('restored')),'title':title,'speaker':d.get('speaker') if d else None,'seconds':d.get('seconds') if d else None})
p.core_properties.title='AT&T / Time Warner — math-expanded Main edition';p.save(OUT)
a=Presentation(OUT)
for s in a.slides:s._element.attrib.pop('show',None)
a.save(SUP/'all-slides.pptx')
# A compact five-slide review deck includes only the new/promoted visible additions.
q=Presentation(OUT);added_ids={s.slide_id for s in new}|{291,296}
for idx in reversed(range(len(q.slides))):
    if q.slides[idx].slide_id not in added_ids:
        el=q.slides._sldIdLst[idx];q.part.drop_rel(el.rId);q.slides._sldIdLst.remove(el)
q.save(HERE/'Five Added Math Slides.pptx')
result={'output':str(OUT),'base':str(BASE),'base_sha256':AUDIT['current']['sha256'],'reconciled_sha256':AUDIT['reconciled']['sha256'],'total':len(p.slides),'visible':len(show),'hidden':len(remaining),'new_physical_slides':len(new),'restored_to_show':2,'net_visible_additions':len(show)-20,'speech_seconds':sum(d['seconds'] for d in SPEC),'handover_seconds':20,'timing_seconds':sum(d['seconds'] for d in SPEC)+20,'manifest':manifest,'visibility_audit':AUDIT['formerly_visible_now_hidden']}
(SUP/'build-manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in result.items() if k not in ['manifest','visibility_audit']},indent=2))
