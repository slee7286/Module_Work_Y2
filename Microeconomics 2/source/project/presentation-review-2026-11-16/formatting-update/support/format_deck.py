"""Consistent native-slide typography and notes-only presenter metadata."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from collections import Counter
import json,re,subprocess
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR,MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ROOT=HERE.parent.parent
INV=json.loads((SUP/'input-inventory.json').read_text());BASE=Path(INV['base'])
OUT=ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Formatted.pptx'
p=Presentation(BASE)
NAVY='14213D';TEAL='137C79';MUTED='596575';LINE='D9DFE7';PALE='E5F2EF';WHITE='FFFFFF';LIGHT='F1F4F6'
NAME=re.compile(r'\b(?:Joel|Jack|Ethan|Siheon|Matteo)(?:\s+(?:Wat|Rose|Gunasekharan|Lee|Hidajat))?(?:[’\']s)?\b')
IDS=re.compile(r'\b(?:[TBMSR]\d{2}|[LCPKND]-\d{2}|DV-\d{2})\b')
for name,pattern in [('regular','Liberation Sans'),('bold','Liberation Sans:style=Bold'),('serif','Liberation Serif')]:
    fontpath=subprocess.check_output(['fc-match','-f','%{file}',pattern],text=True).strip();pdfmetrics.registerFont(TTFont(name,fontpath))

def walk(shapes):
    for sh in list(shapes):
        yield sh
        if sh.shape_type==6:yield from walk(sh.shapes)

def txt(s,value,x,y,w,h,size=12,color=MUTED,bold=False,font='Liberation Sans'):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));sh.name='Consistent '+('heading' if font.endswith('Serif') else 'label');tf=sh.text_frame;tf.word_wrap=True
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    pa=tf.paragraphs[0];pa.text=value;pa.font.name=font;pa.font.size=Pt(size);pa.font.bold=bold;pa.font.color.rgb=RGBColor.from_string(color);pa.space_after=pa.space_before=Pt(0);pa.line_spacing=1.05
    return sh

def delete(sh):sh._element.getparent().remove(sh._element)
def effective(pa,run=None):
    font=run.font if run is not None else pa.font
    size=font.size or pa.font.size
    return size.pt if size else 22

def longest_lines(value,width,size,font='regular'):
    count=0
    for paragraph in value.split('\n'):
        if not paragraph:count+=.5;continue
        line=''
        for word in paragraph.split():
            proposal=line+' '+word if line else word
            if pdfmetrics.stringWidth(proposal,font,size)>width and line:count+=1;line=word
            else:line=proposal
        count+=1
    return count

def style_frame(tf,desired,available_w,available_h,serif=False,minsize=16):
    tf.word_wrap=True;tf.auto_size=MSO_AUTO_SIZE.NONE
    tf.margin_left=tf.margin_right=Inches(.025);tf.margin_top=tf.margin_bottom=0
    sizes=[s for s in [desired,22,20,18,17,16,15,14,13,12,11,10] if minsize<=s<=desired]
    sizes=list(dict.fromkeys(sizes));font='serif' if serif else 'regular';chosen=desired
    for size in sizes:
        required=longest_lines(tf.text,available_w/12700-4,size,font)*size*1.08
        if required<=available_h/12700+1:chosen=size;break
    else:chosen=min(sizes) if sizes else desired
    for pa in tf.paragraphs:
        pa.font.name='Liberation Serif' if serif else 'Liberation Sans';pa.font.size=Pt(chosen);pa.space_before=pa.space_after=Pt(0);pa.line_spacing=1.05
        for r in pa.runs:
            r.font.name=pa.font.name;r.font.size=Pt(chosen)
    return chosen

# Resolve metadata from the actual inherited package and the current new-slide spec.
oldspec=json.loads((HERE.parent/'reconciliation-main/main-blueprint.json').read_text())['main']
oldmanifest=json.loads((HERE.parent/'reconciliation-main/build-manifest.json').read_text())['manifest']
olddeck=Presentation(ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Reconciled.pptx')
meta={s.slide_id:{**row} for s,row in zip(olddeck.slides,oldmanifest)}
for d,s in zip(json.loads((HERE.parent/'outcome-update/support/slides.json').read_text())['slides'],list(p.slides)[13:20]):meta[s.slide_id]=d
changes=[];fits=[];metadata=[]
for no,s in enumerate(p.slides,1):
    original_notes=s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
    row=meta.get(s.slide_id,{});speaker=row.get('speaker')
    # Backup owner labels are authoritative for development sections, not inferred from citations.
    if not speaker:
        for sh in walk(s.shapes):
            if sh.has_text_frame and (sh.top<Inches(.8) or sh.left>Inches(10.5) and sh.top>Inches(6.8)):
                match=NAME.search(sh.text)
                if match:speaker=match.group(0).split()[0];break
    ident=row.get('id',f'PHYSICAL-{no}')
    moved=[];replacements=[];titles=[]
    for sh in walk(s.shapes):
        if sh.has_text_frame and .79<sh.top/914400<1.21 and sh.width>Inches(8):titles.append(sh)
    cover=no==1
    for sh in walk(s.shapes):
        if sh.has_text_frame:
            value=sh.text
            if sh.top<Inches(.8) or sh.top>=Inches(6.89) or re.fullmatch(r'(?:Team\s*·\s*)?[TBMSR]\d{2}',value.strip()) or value.startswith('Team A6:') or (cover and value.startswith('Main-base reconciliation')):
                if value.strip():moved.append(value)
                delete(sh);continue
            if NAME.search(value) or IDS.search(value):
                before=value
                for pa in sh.text_frame.paragraphs:
                    # Preserve run structure when possible; remove presenter possessives, not source authors.
                    for r in pa.runs:
                        r.text=NAME.sub('',r.text);r.text=IDS.sub('',r.text)
                    if NAME.search(pa.text) or IDS.search(pa.text):pa.text=IDS.sub('',NAME.sub('',pa.text))
                # Repairs are exact and semantic-free, recorded below.
                repaired=sh.text.replace('into ’s game','into the offer game').replace('into  game','into the offer game').replace(' ’s section',' the next section').replace(' section asks','The next section asks').replace('.  now examines','. The next section examines')
                repaired=re.sub(r'[ \t]{2,}',' ',repaired).strip()
                if repaired!=sh.text:sh.text_frame.text=repaired
                replacements.append({'before':before,'after':sh.text})
        elif sh.shape_type!=6 and (sh.top<Inches(.8) or sh.top>=Inches(6.89)):
            delete(sh)
        if sh.has_table:
            for ri,tablerow in enumerate(sh.table.rows):
                for ci,c in enumerate(tablerow.cells):
                    if NAME.search(c.text):
                        before=c.text;c.text=NAME.sub('',c.text).strip()
                        if no==28 and ci==1:c.text=['Stage','Opening','Theory','Response','Evidence','Conclusion'][ri]
                        replacements.append({'before':before,'after':c.text})
                    if no==28 and ri==0 and ci==1:c.text='Stage'
    # Native content keeps its geometry. Only headers, labels and oversized frames are harmonised.
    s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor.from_string(WHITE)
    for sh in walk(s.shapes):
        if sh.has_text_frame:
            tf=sh.text_frame
            if not tf.text.strip():continue
            if sh in titles:
                sh.left=Inches(.7);sh.top=Inches(.87);sh.width=Inches(11.93);sh.height=Inches(.86)
                n=style_frame(tf,30,sh.width,sh.height,True,28)
                for pa in tf.paragraphs:
                    pa.font.bold=False;pa.font.color.rgb=RGBColor.from_string(NAVY)
                    for r in pa.runs:r.font.bold=False;r.font.color.rgb=RGBColor.from_string(NAVY)
            elif cover:
                value=tf.text
                if value=='AT&T / Time Warner':
                    sh.left=Inches(.7);sh.top=Inches(2.0);sh.width=Inches(11.93);sh.height=Inches(1.0)
                    style_frame(tf,48,sh.width,sh.height,True,46)
                elif value.startswith('Based on '):
                    sh.top=Inches(6.3);sh.height=Inches(.65);style_frame(tf,13,sh.width,sh.height,False,12)
                else:style_frame(tf,22,sh.width,sh.height,False,18)
            else:
                pa=tf.paragraphs[0];r=pa.runs[0] if pa.runs else None;old=effective(pa,r)
                if sh.top>Inches(6.72):desired=12
                elif sh.height<Inches(.31):desired=14
                elif old>=35:desired=38
                elif old>=25:desired=26
                elif old>=17:desired=22
                elif old>=14:desired=20
                else:desired=18
                # Tight mathematical/diagram labels need an explicit compact tier, not tiny footnotes.
                minimum=12 if desired<=14 else 17 if no<=20 else 13
                n=style_frame(tf,desired,sh.width,sh.height,False,minimum)
                fits.append({'physical':no,'shape':sh.shape_id,'size':n,'desired':desired,'text':tf.text})
                # White lettering on coloured native nodes remains white.
                for pa in tf.paragraphs:
                    for r in pa.runs:
                        try:c=str(r.font.color.rgb)
                        except (AttributeError,TypeError):c=None
                        if c not in [WHITE,TEAL,'AB4C3B']:r.font.color.rgb=RGBColor.from_string(NAVY if old>=14 else MUTED)
        if sh.has_table:
            tab=sh.table
            for ri,tablerow in enumerate(tab.rows):
                for ci,c in enumerate(tablerow.cells):
                    try:old_fill=str(c.fill.fore_color.rgb)
                    except (AttributeError,TypeError):old_fill=None
                    c.fill.solid();c.fill.fore_color.rgb=RGBColor.from_string(NAVY if ri==0 else LIGHT if ci==0 else WHITE)
                    # In matrices, colour carries equilibrium/change semantics, not decoration.
                    if ri>0 and ci>0 and old_fill in ['E3F2F0','E5F2EF','FBEDEA']:
                        c.fill.fore_color.rgb=RGBColor.from_string(PALE if old_fill in ['E3F2F0','E5F2EF'] else 'FBEDEA')
                    # Retain the actual Nash cell emphasis in the two main retail matrices.
                    if (no,ri,ci) in [(7,1,1),(8,1,2)]:c.fill.fore_color.rgb=RGBColor.from_string(PALE)
                    c.margin_left=c.margin_right=Inches(.12);c.margin_top=c.margin_bottom=Inches(.06)
                    size=18 if no in [7,8,11] else 15 if no<=20 else 14
                    style_frame(c.text_frame,size,tab.columns[ci].width-Inches(.24),tablerow.height-Inches(.12),False,16 if no<=20 else 12)
                    for pa in c.text_frame.paragraphs:
                        pa.font.color.rgb=RGBColor.from_string(WHITE if ri==0 else NAVY);pa.font.bold=ri==0
                        for run in pa.runs:run.font.color.rgb=pa.font.color.rgb;run.font.bold=ri==0 or run.font.bold
    # Targeted layout fixes after typography changes; retain the actual numeric content.
    def by_id(ident):return next((sh for sh in s.shapes if sh.shape_id==ident),None)
    def place(ident,x,y,w,h,size=18):
        sh=by_id(ident)
        if sh is None:return
        sh.left=Inches(x);sh.top=Inches(y);sh.width=Inches(w);sh.height=Inches(h)
        if sh.has_text_frame:style_frame(sh.text_frame,size,sh.width,sh.height,False,size)
        return sh
    if no==1:
        # The inherited cover used white text on navy; explicitly recolour for white paper.
        for sh in s.shapes:
            if not sh.has_text_frame:continue
            for pa in sh.text_frame.paragraphs:
                pa.font.color.rgb=RGBColor.from_string(NAVY)
                for run in pa.runs:run.font.color.rgb=RGBColor.from_string(NAVY)
        place(2,.7,1.1,11.93,.5,18)
        title=place(3,.7,2.25,11.93,1.05,48)
        style_frame(title.text_frame,48,title.width,title.height,True,48)
        place(4,.7,3.55,11.93,1.0,26)
        place(7,.7,6.15,11.93,.65,13)
    if no==2:
        # Keep diagram annotations away from nodes and the dated timeline.
        place(20,.7,3.18,1.8,.64,15)
        place(21,6.02,3.1,2.1,.65,14)
        place(26,8.75,4.24,3.88,1.18,15)
    if no in [5,6,10,13]:
        for sh in s.shapes:
            if sh.has_text_frame and sh.text.startswith(('SPE:','Selected SPE:')):
                sh.top=Inches(6.16);sh.height=Inches(.62)
                style_frame(sh.text_frame,20,sh.width,sh.height,False,18)
    if no==9:
        place(9,.7,2.02,5.5,.6,18)
        for ident in [13,15,17,19]:
            sh=by_id(ident);style_frame(sh.text_frame,17,sh.width,sh.height,False,17)
        place(20,.7,5.96,5.5,.71,16)
        place(22,7.05,2.07,5.58,.35,14)
        # Restore the economically essential unit that used to live in a long source footer.
        txt(s,'Per subscriber per month · versus no merger',7.05,6.62,5.58,.23,12,MUTED)
    if no==15:
        for j,ident in enumerate([10,11,12,13]):place(ident,7.65,3.15+j*.72,4.7,.66,20)
    if no==25:
        place(25,.95,4.98,11.43,1.35,16)
        place(26,.7,6.5,11.93,.36,16)
    if no==28:
        tab=next(sh.table for sh in s.shapes if sh.has_table)
        tab.columns[1].width=Inches(1.35);tab.columns[2].width=Inches(3.05)
        for tablerow in tab.rows:
            style_frame(tablerow.cells[1].text_frame,14,Inches(1.11),tablerow.height-Inches(.12),False,12)
    # One low-noise header/footer system, without presenter names, folios or internal references.
    txt(s,'AT&T / TIME WARNER',.7,.34,11.93,.24,11,MUTED)
    line=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(.7),Inches(6.94),Inches(11.93),Inches(.012));line.name='Consistent footer rule';line.fill.solid();line.fill.fore_color.rgb=RGBColor.from_string(LINE);line.line.fill.background()
    footer='Illustrative teaching values—not empirical estimates. Sources and full qualifications in slide notes.' if no in [3,5,6,7,8,10,13] else 'Sources and detailed references in slide notes.'
    txt(s,footer,.7,7.04,11.93,.23,11,MUTED)
    noteheader=f'PRESENTATION METADATA — NOT FOR PROJECTION\nPresenter: {speaker or "Team / reference material"}\nInternal slide reference: {ident}\nPhysical position: {no}\nStatus: {"Hidden backup" if s._element.get("show")=="0" else "Main show"}\n'
    if moved:noteheader+='\nMOVED FROM THE PROJECTED SLIDE\n'+'\n'.join(moved)+'\n'
    if replacements:noteheader+='\nPRESENTER-LABEL CLEANUP\n'+'\n'.join(x['before']+' → '+x['after'] for x in replacements)+'\n'
    s.notes_slide.notes_text_frame.text=noteheader+'\nORIGINAL SCRIPT, SOURCES AND QUALIFICATIONS — PRESERVED\n\n'+original_notes
    metadata.append({'physical':no,'slide_id':s.slide_id,'speaker':speaker,'id':ident,'hidden':s._element.get('show')=='0'})
    changes.append({'physical':no,'moved_to_notes':moved,'presenter_label_replacements':replacements})
p.core_properties.title='AT&T / Time Warner — consistent formatting';p.core_properties.comments='Formatted from Outcome Update. Presenters and internal IDs are notes-only. Content, slide order and hidden status preserved.'
p.save(OUT)
# New-ending-only companion for easy team review.
q=Presentation(OUT)
for idx in reversed(range(len(q.slides))):
    if not 13<=idx<20:
        el=q.slides._sldIdLst[idx];q.part.drop_rel(el.rId);q.slides._sldIdLst.remove(el)
q.save(HERE/'Formatted Ending Slides.pptx')
# A disposable rendering copy exposes backups without changing the delivered show.
a=Presentation(OUT)
for s in a.slides:s._element.attrib.pop('show',None)
a.save(HERE/'support/all-slides.pptx')
manifest={'base':str(BASE),'output':str(OUT),'base_sha256':INV['sha256'],'total':len(p.slides),'visible':sum(s._element.get('show')!='0' for s in p.slides),'metadata':metadata,'changes':changes,'fits':fits}
(SUP/'build-manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in manifest.items() if k not in ['metadata','changes','fits']},indent=2))
print('Reduced below17pt main body:',[(x['physical'],x['text'],x['size']) for x in fits if x['physical']<=20 and x['size']<17])
