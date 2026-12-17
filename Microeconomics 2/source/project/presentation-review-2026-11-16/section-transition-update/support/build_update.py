"""Integrate revised native speaker decks, preserve originals, and add an uncertainty bridge.

Cross-deck transfer clones the complete reachable OPC relationship graph rather than
copying just shape XML. Every imported slide keeps its layouts, master, theme,
notes, pictures, and external links. Notes masters use the base's existing master.
"""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from urllib.parse import unquote
from collections import Counter
import json,posixpath,re,zipfile,math
from lxml import etree as ET
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';PROJECT=HERE.parent.parent
INV=json.loads((SUP/'input-inventory.json').read_text())
OUTPUT=PROJECT/'Group Work/A6 Comprehensive Development Deck - Speaker Transitions.pptx'
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
REL='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
RT=NS['r']+'/'
INK='14213D';TEAL='137C79';MUTED='596575';PALE='E5F2EF';RULE='D9DFE7'

def xml(blob):return ET.fromstring(blob,ET.XMLParser(resolve_entities=False,no_network=True))
def blob(el):return ET.tostring(el,xml_declaration=True,encoding='UTF-8',standalone=True)
def resolve(source,target):
    target=unquote(target.split('#',1)[0])
    return posixpath.normpath(target.lstrip('/') if target.startswith('/') else posixpath.join(posixpath.dirname(source),target))
def relname(name):return posixpath.join(posixpath.dirname(name),'_rels',posixpath.basename(name)+'.rels')
def readzip(path):
    with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in z.namelist() if not n.endswith('/')}
def savez(path,parts):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in parts.items():z.writestr(name,data)

def graft():
    parts=readzip(INV['base']['snapshot']);types=xml(parts['[Content_Types].xml'])
    root=xml(parts['ppt/presentation.xml']);rels=xml(parts['ppt/_rels/presentation.xml.rels'])
    sids=root.find('p:sldIdLst',NS);masters=root.find('p:sldMasterIdLst',NS)
    nextid=max(int(x.get('id')) for x in sids)+1
    mastermid=max(int(x.get('id')) for x in masters)+1
    all_rids={x.get('Id') for x in rels};records=[];part_maps={}
    base_notes=next(resolve('ppt/presentation.xml',r.get('Target')) for r in rels if r.get('Type')==RT+'notesMaster')
    defaults={x.get('Extension'):x.get('ContentType') for x in types if ET.QName(x).localname=='Default'}
    overrides={x.get('PartName') for x in types if ET.QName(x).localname=='Override'}
    def relationship(target,kind):
        i=1
        while 'rId'+str(i) in all_rids:i+=1
        rid='rId'+str(i);all_rids.add(rid)
        ET.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=RT+kind,Target=posixpath.relpath(target,'ppt'))
        return rid
    for source in ['ethan','siheon']:
        src=readzip(INV[source]['snapshot']);sct=xml(src['[Content_Types].xml'])
        src_types={x.get('PartName','').lstrip('/'):x.get('ContentType') for x in sct if ET.QName(x).localname=='Override'}
        src_defaults={x.get('Extension'):x.get('ContentType') for x in sct if ET.QName(x).localname=='Default'}
        mapping={}
        def clone(name):
            if name in mapping:return mapping[name]
            if name not in src:raise ValueError(f'Missing source OPC target: {source}:{name}')
            typ=src_types.get(name,src_defaults.get(name.rsplit('.',1)[-1]))
            if typ and typ.endswith('notesMaster+xml'):
                mapping[name]=base_notes;return base_notes
            dst=f'ppt/imports/{source}/{name}';mapping[name]=dst;parts[dst]=src[name]
            if '/'+dst not in overrides:
                ET.SubElement(types,'{'+CT+'}Override',PartName='/'+dst,ContentType=typ)
                overrides.add('/'+dst)
            rname=relname(name)
            if rname in src:
                rr=xml(src[rname])
                for r in rr:
                    if r.get('TargetMode')=='External':continue
                    oldtarget=r.get('Target');newtarget=clone(resolve(name,oldtarget))
                    fragment='#'+oldtarget.split('#',1)[1] if '#' in oldtarget else ''
                    r.set('Target',posixpath.relpath(newtarget,posixpath.dirname(dst))+fragment)
                parts[relname(dst)]=blob(rr)
            return dst
        sr=xml(src['ppt/presentation.xml']);srrels=xml(src['ppt/_rels/presentation.xml.rels'])
        rmap={r.get('Id'):r for r in srrels}
        for index,sid in enumerate(sr.find('p:sldIdLst',NS),1):
            path=clone(resolve('ppt/presentation.xml',rmap[sid.get('{'+NS['r']+'}id')].get('Target')))
            new=deepcopy(sid);new.set('id',str(nextid));new.set('{'+NS['r']+'}id',relationship(path,'slide'));sids.append(new)
            records.append({'source':source,'source_physical':index,'source_slide_id':int(sid.get('id')),'slide_id':nextid})
            nextid+=1
        for original,dst in list(mapping.items()):
            if src_types.get(original,'').endswith('slideMaster+xml'):
                rid=relationship(dst,'slideMaster');ET.SubElement(masters,'{'+NS['p']+'}sldMasterId',id=str(mastermid),attrib={'{'+NS['r']+'}id':rid});mastermid+=1
        part_maps[source]=mapping
    parts['ppt/presentation.xml']=blob(root);parts['ppt/_rels/presentation.xml.rels']=blob(rels);parts['[Content_Types].xml']=blob(types)
    savez(SUP/'imported-native.pptx',parts)
    return records,part_maps

def iter_shapes(items):
    for s in items:
        yield s
        if s.shape_type==6:yield from iter_shapes(s.shapes)
def strings(slide):
    out=[]
    for s in iter_shapes(slide.shapes):
        if s.has_text_frame and s.text.strip():out.append(s.text)
        if s.has_table:out.extend(' | '.join(c.text for c in row.cells) for row in s.table.rows)
    return out

def txt(s,value,x,y,w,h,size=22,bold=False,color=INK,serif=False):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));sh.name='Transition '+value[:35]
    tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.015);tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(value.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name='Liberation Serif' if serif else 'Liberation Sans';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=RGBColor.from_string(color);p.space_before=p.space_after=Pt(0);p.line_spacing=1.05
    return sh

def rect(s,x,y,w,h,color):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=RGBColor.from_string(color);sh.line.fill.background();return sh

def set_text(sh,value,size=None):
    tf=sh.text_frame;p0=tf.paragraphs[0];ppr=deepcopy(p0._p.pPr) if p0._p.pPr is not None else None
    rpr=deepcopy(p0.runs[0]._r.rPr) if p0.runs and p0.runs[0]._r.rPr is not None else None
    tf.clear();p=tf.paragraphs[0]
    if ppr is not None:
        if p._p.pPr is not None:p._p.remove(p._p.pPr)
        p._p.insert(0,ppr)
    run=p.add_run();run.text=value
    if rpr is not None:run._r.insert(0,rpr)
    if size is not None:p.font.size=run.font.size=Pt(size)
    return sh

def replace(slide,old,new,size=None):
    matches=[sh for sh in iter_shapes(slide.shapes) if sh.has_text_frame and sh.text==old]
    if len(matches)!=1:raise ValueError(f'Expected one text shape: {old!r}; found {len(matches)}')
    return set_text(matches[0],new,size)

def clear_shape(sh):sh._element.getparent().remove(sh._element)
def prior_script(notes):
    m=re.search(r'CURRENT SPOKEN SCRIPT\n(.*?)(?=\n\n(?:ARCHIVED|MATH|PRIOR|PRESENTATION)|\Z)',notes,re.S)
    return m.group(1).strip() if m else ''

records,part_maps=graft();p=Presentation(SUP/'imported-native.pptx');slides=list(p.slides);byid={s.slide_id:s for s in slides}
original={s.slide_id:INV['base']['slides'][i] for i,s in enumerate(slides[:len(INV['base']['slides'])])}
imported={(r['source'],r['source_physical']):byid[r['slide_id']] for r in records}
orig_notes={s.slide_id:(s.notes_slide.notes_text_frame.text if s.has_notes_slide else '') for s in slides}
changes=[]
# Keep the revised source's intentional hidden appendix hidden. Use real flags, not page labels.
for r in records:
    s=byid[r['slide_id']]
    if r['source']=='ethan':
        for sh in list(iter_shapes(s.shapes)):
            if sh.has_text_frame and (sh.text.strip()=='3' or re.fullmatch(r'\d+ / 16',sh.text.strip())):clear_shape(sh)
            elif sh.has_text_frame and 'Arbitration and the two forecasts' in sh.text:
                set_text(sh,'AT&T / TIME WARNER',11);sh.left=Inches(.7);sh.top=Inches(.34);sh.width=Inches(11.93);sh.height=Inches(.24)
        for el in s._element.iter():
            if ET.QName(el).localname in ['latin','ea','cs'] and el.get('typeface') in ['Arial','Georgia','Cambria Math']:
                el.set('typeface','Liberation Sans' if el.get('typeface')=='Arial' else 'Liberation Serif')
        txt(s,'Sources, illustrative assumptions and qualifications in slide notes.',.7,7.04,11.93,.23,11,color=MUTED)

# Make Ethan's comparison agree with the caveats already in his source notes.
e=imported['ethan',2]
replace(e,'m   Recapture profit','m: contribution proxy\n(customer lifetime value)',13)
replace(e,'$1,324','$1,324 LTV',17);replace(e,'$821','$821 LTV',17)
replace(e,'Newer margins reflect less profit per recaptured subscriber and increased competition.','Different dated customer lifetime values; convert the horizon before using monthly m.',13)
replace(e,'L: historical loss evidence','L: historical loss benchmark',13)
replace(e,'Controlled for the industry decline. Too much subscriber loss was attributed to previous blackout','Suddenlink–Viacom benchmark: trend correction gives 4.8%. Turner’s DOJ input was 9%.',13)
replace(e,'d','Outside-pay-TV share\n(not DIRECTV diversion d)',13)
replace(e,'More leavers quit paid TV, possibly as consumers shift away from cable. Fewer consumers switch to DIRECTV','10% / 20% are outside-pay-TV assumptions used to model diversion; neither is d itself.',13)
changes.append({'source':'ethan','source_physical':2,'change':'Label LTV, historical loss benchmarks and outside-pay-TV shares correctly; preserve reported values.'})
e=imported['ethan',7]
replace(e,'Turner’s commitment removes blackout leverage','Continued carriage constrains the blackout channel')
replace(e,'Retail Price Effect','Blackout channel')
replace(e,'During arbitration, channels stay live and removes blackout-driven diversion. Thus, L → 0, and Δw = (1 − α)mLd → 0.','With effective continued carriage, blackout-driven departures are suppressed: L → 0 implies Δw → 0 for this channel—not the whole retail effect.',14)
replace(e,'Self-enforcing','Privately enforceable')
replace(e,'Privately enforceable without government monitoring. ','The rival can enforce the commitment privately; effectiveness still depends on costs, access and the benchmark.',14)
changes.append({'source':'ethan','source_physical':7,'change':'Distinguish the protected blackout channel from the overall retail effect; avoid unconditional enforceability.'})
e=imported['ethan',9]
replace(e,'Turner’s net arbitration payoff must not exceed 10, while rivals arbitration costs must remain sufficiently low for credible arbitration','A net Turner payoff below 10 makes acceptance strict. At 10, accepting Low ties. The rival’s arbitration option must remain credible.',14)
changes.append({'source':'ethan','source_physical':9,'change':'Preserve the strict-inequality/tie distinction for the revised (8,85) continuation.'})
e=imported['ethan',10]
sh=replace(e,'Both mechanisms lead to the same low-fee equilibrium. ','Same teaching outcome; uncertain real-world magnitude. Next: test the inputs against the evidence.',15);sh.height=Inches(.56)
changes.append({'source':'ethan','source_physical':10,'change':'Add a direct handover from the teaching equilibria to Siheon’s uncertainty and evidence section.'})

s=imported['siheon',1]
replace(s,'Four inputs: what changes—and what is not comparable','Start with the inputs: which comparisons are valid?')
changes.append({'source':'siheon','source_physical':1,'change':'Reframe the input table as an audit of the forecasts just presented.'})
s=imported['siheon',2]
replace(s,'Algebraic sensitivity—not estimated inputs. Match horizons and definitions; require a positive baseline increment.','Sensitivity—not a measured confidence interval. Next: compare the predictions with actual fees.',19)
changes.append({'source':'siheon','source_physical':2,'change':'Link the sensitivity calculation to the following fee evidence.'})
s=imported['siheon',3]
replace(s,'Turner’s early fee evidence supports caution—not certainty','From predictions to evidence: what happened to fees?')
changes.append({'source':'siheon','source_physical':3,'change':'Explicitly move from model sensitivity to observed fees; keep the original chart and all qualifications.'})

# One new, editable slide belongs at the beginning of Siheon's entire revised section.
bridge=p.slides.add_slide(p.slide_layouts[0])
for sh in list(bridge.shapes):clear_shape(sh)
bridge.background.fill.solid();bridge.background.fill.fore_color.rgb=RGBColor(255,255,255)
txt(bridge,'AT&T / TIME WARNER',.7,.34,11.93,.24,11,color=MUTED)
txt(bridge,'Useful mechanisms—not precise predictions',.7,.87,11.93,.86,30,serif=True)
rect(bridge,.7,1.79,11.93,.012,RULE)
txt(bridge,'The models so far',.88,2.02,5.55,.36,21,True,TEAL)
txt(bridge,'Explain incentives using illustrative payoffs;\nthey do not calibrate the actual merger effect.',.88,2.47,5.55,.74,19)
txt(bridge,'DOJ and AT&T estimates',6.95,2.02,5.55,.36,21,True,TEAL)
txt(bridge,'Depend on disputed inputs—not observed\nwholesale or retail effects.',6.95,2.47,5.55,.74,19)
txt(bridge,'Δw = (1 − α) × m × L × d',.88,3.47,11.4,.61,33,serif=True)
txt(bridge,'Bargaining weight · contribution · departures · DIRECTV diversion',.88,4.17,11.4,.39,19,color=MUTED)
txt(bridge,'Input uncertainty can compound into a wide range of fee predictions.',.88,4.85,11.4,.72,23)
txt(bridge,'No uncertainty interval is estimated here; uncertainty does not prove every estimate wrong.',.88,5.57,11.4,.36,15,color=MUTED)
rect(bridge,.7,6.10,11.93,.70,PALE)
txt(bridge,'Check the inputs, show the sensitivity, then compare the predictions with evidence.',.87,6.16,11.59,.54,20,True,TEAL)
rect(bridge,.7,6.94,11.93,.012,RULE)
txt(bridge,'Δw is the wholesale increment, not the net retail bill effect. Definitions and sources in notes.',.7,7.04,11.93,.23,11,color=MUTED)
bridge_script="The models Joel, Jack and Ethan have shown explain possible mechanisms, not accurate case-specific point predictions. The DOJ and AT&T calculations also depend on disputed inputs. In this expression the bargaining term, contribution, departures and diversion multiply, so uncertainty can compound. That does not prove either forecast wrong or give us a measured variance. We need to audit the inputs, show sensitivity, then compare the predictions with evidence."

# Authoritative imported Siheon section includes the two outcome slides previously owned by Matteo.
# Archive their originals rather than repeat the same material under a second speaker.
archive_reasons={}
for sid,row in original.items():
    if row['visible'] and row['speaker'] in ['Ethan','Siheon']:archive_reasons[sid]='Superseded by the newly supplied '+row['speaker']+' section.'
for sid in [319,320]:
    if not any(strings(imported['siheon',i])==strings(byid[sid]) for i in range(1,7)):
        raise ValueError('Expected exact duplicate outcome slide before archiving: '+str(sid))
    archive_reasons[sid]='Exact outcome slide now included in the supplied Siheon-Final section; preserve here as a hidden duplicate.'
archive_reasons[296]='Superseded costless-arbitration summary: the revised Ethan section instead uses net (8,85), with strict acceptance.'
front=[byid[r['slide_id']] for r in INV['base']['slides'] if r['visible'] and r['speaker'] in ['Joel','Jack']]
ethan=[imported['ethan',r['physical']] for r in INV['ethan']['slides'] if r['visible']]
siheon=[bridge]+[imported['siheon',r['physical']] for r in INV['siheon']['slides'] if r['visible']]
ending=[byid[r['slide_id']] for r in INV['base']['slides'] if r['visible'] and r['speaker'] not in ['Joel','Jack','Ethan','Siheon'] and r['slide_id'] not in archive_reasons]
show=front+ethan+siheon+ending;visible_ids={s.slide_id for s in show}
order=show+[s for s in slides if s.slide_id not in visible_ids]
allslides=list(p.slides);elements={s.part:e for s,e in zip(allslides,list(p.slides._sldIdLst))}
ids_by_part={s.part:s.slide_id for s in allslides}
for el in list(p.slides._sldIdLst):p.slides._sldIdLst.remove(el)
for s in order:
    if ids_by_part[s.part] in visible_ids:s._element.attrib.pop('show',None)
    else:s._element.set('show','0')
    p.slides._sldIdLst.append(elements[s.part])

ethan_scripts={
1:"The DOJ forecast already included the markup saving. The defence made two different responses: different inputs could reduce the predicted retail effect, and arbitration could change the fallback after failed negotiations. The chapter compares plus twenty-seven cents with minus forty-eight cents per subscriber per month, relative to no merger. These are competing forecasts, not realised changes.",
2:"The comparison is not four directly measured replacement parameters. The dollar figures are dated customer lifetime values, not monthly contribution. The loss figures concern a historical Suddenlink benchmark, while the original Turner input was nine percent. The ten and twenty percent assumptions concern the outside-pay-TV option, not DIRECTV diversion itself. Equal bargaining weights were assumed rather than measured.",
3:"Hold the bargaining weight fixed. Lower contribution, departures or diversion reduces recapture value. In our illustrative offer game that can lower Turner's rejection payoff from twenty to five. This is a change in the incentive to refuse an offer, not a calculation of a real dollar fee.",
4:"Work backwards again. After Low, Turner accepts ten rather than rejecting for five. After High, it accepts thirty rather than five. Anticipating both acceptances, the rival offers Low because ninety exceeds seventy. Lower recapture restores the low-fee outcome in this teaching game; five is an illustrative fallback, not a calibrated case estimate.",
5:"The teaching game explains why weaker recapture can reduce wholesale pressure. It does not calculate the retail forecasts. Those also include double-marginalisation savings and retail responses. The chapter's defence specification predicts minus forty-eight cents rather than the DOJ's plus twenty-seven; trial testimony reported minus fifty-two under a distinct specification. The second response changes the fallback itself.",
6:"Final-offer arbitration is not splitting the difference. If negotiation fails, an eligible rival can invoke the process, channels continue to be carried, and each side submits a complete final offer. The arbitrator selects one binding offer under the benchmark. That possibility changes the payoff from failing to reach agreement, even when the parties settle without a hearing.",
7:"Turner offered seven years of arbitration to about a thousand distributors. With effective continued carriage there is no blackout-driven departure during that dispute, so this recapture channel is constrained. That does not set the whole retail-price effect to zero. Private enforcement still depends on a usable process; coverage, costs, duration and the disputed fair-value benchmark matter.",
8:"This revised teaching example assumes a Low award giving ten and ninety before costs. Subtract illustrative costs of two and five: the continuation is eight and eighty-five, not ten and ninety. Turner strictly accepts Low because ten exceeds eight. It also accepts High; the rival chooses Low because ninety exceeds seventy. This is an assumed award, not a guaranteed real arbitration result.",
9:"The result depends on the contract and the continuation. The award must be binding, carriage must continue, and invoking arbitration must remain credible. A net Turner payoff below ten makes acceptance of Low strict. At ten it becomes a tie. Different awards, costs, delays or repeated negotiation can change that conclusion.",
10:"These are distinct mechanisms. Weaker recapture changes the blackout payoff from twenty, zero to five, zero; arbitration replaces blackout with net eight, eighty-five. Both select Low in these examples, but that shared result does not validate a real-world forecast. Siheon will now examine how reliable the magnitudes are and what the evidence can actually establish."
}
source_lookup={r['slide_id']:r for r in records};manifest=[]
for i,s in enumerate(p.slides,1):
    src=source_lookup.get(s.slide_id);base=original.get(s.slide_id);visible=s.slide_id in visible_ids
    owner='Siheon' if s is bridge or src and src['source']=='siheon' else 'Ethan' if src else base['speaker']
    script=bridge_script if s is bridge else ethan_scripts.get(src['source_physical'],'') if src and src['source']=='ethan' else prior_script(orig_notes.get(s.slide_id,''))
    if src and src['source']=='siheon' and src['source_physical']==1:script='Before choosing either side’s numbers, check that the inputs are comparable. '+script
    if src and src['source']=='siheon' and src['source_physical']==2:script+=' Next, compare these conditional predictions with the observed affiliate-fee evidence.'
    if src and src['source']=='siheon' and src['source_physical']==4:script='Affiliate fees are not household bills. '+script
    if src and src['source']=='siheon' and src['source_physical']==5:script='Return to the efficiency mechanism introduced earlier: did the savings reach viewers? '+script
    if src and src['source']=='siheon' and src['source_physical']==6:script+=' Matteo will now bring these economic and outcome uncertainties back to the court decision and our conditional verdict.'
    if base and visible and s==front[-1]:script+=' Ethan will explain why the defence disputed that calibration and how arbitration changes the fallback.'
    if base and visible and s.slide_id==318:script='Against that mixed evidence, what did the courts actually decide? '+script
    title=next((t for t in strings(s) if t!='AT&T / TIME WARNER' and t.strip()!='Microeconomics 2 group presentation'),'Untitled')
    source='new bridge' if s is bridge else src['source'] if src else 'base'
    reason=archive_reasons.get(s.slide_id,'Hidden appendix retained from the supplied speaker deck.' if src and not visible else 'Previously hidden backup retained.' if not visible else '')
    old=orig_notes.get(s.slide_id,'')
    header=f"CURRENT SPEAKER-SECTION UPDATE — preparation only\nPresenter: {owner or 'Archived / unassigned'}\nCurrent physical position: {i}\nStatus: {'Visible main show' if visible else 'HIDDEN BACKUP'}\nSource: {source}"+(f" / original physical slide {src['source_physical']}" if src else '')+'\n'
    if visible:header+='\nCURRENT SPOKEN SCRIPT\n'+script+'\n'
    else:header+='\nARCHIVE REASON\n'+reason+'\n'
    if s is bridge:header+='\nSOURCE AND CLAIM BOUNDARIES\nTeaching-model limitations cover Joel, Jack and Ethan. Retained Chapter 5 IV.C–V and its technical appendix; main-handoff/MODEL-AND-VISUAL-SPEC.md sections 2, 6–8; supplied Ethan slides 2, 5, 9–10 and Siheon slides 1–3. Δw is the wholesale increment, not the net retail forecast. Multiplication propagates sensitivity; no input distributions, covariance matrix, confidence interval or measured statistical variance has been estimated. Uncertainty does not prove every model or point estimate false, and the earlier models remain internally valid illustrations under their assumptions. L retains the source-specific loss construction and monetary horizon must match m.\n'
    s.notes_slide.notes_text_frame.text=header+('\nORIGINAL SOURCE NOTES — preserved verbatim, historical numbering / ownership / timing may be superseded\n'+old if old else '')
    manifest.append({'physical':i,'slide_id':s.slide_id,'visible':visible,'speaker':owner,'source':source,'source_physical':src['source_physical'] if src else base['physical'] if base else None,'source_slide_id':src['source_slide_id'] if src else base['slide_id'] if base else None,'title':title,'script':script if visible else None,'archive_reason':reason,'body':strings(s),'words':len(re.findall(r"\b[\w’'-]+\b",script)) if visible else 0})
p.core_properties.title='AT&T / Time Warner — revised speaker sections and uncertainty bridge'
p.core_properties.subject='Native revised Ethan section immediately followed by Siheon; earlier versions retained as hidden backups.'
p.save(OUTPUT)
# PDF/rendering inputs: an all-slides audit plus a portable seven-slide Siheon section.
q=Presentation(OUTPUT)
for s in q.slides:s._element.attrib.pop('show',None)
q.save(SUP/'all-slides.pptx')
q=Presentation(OUTPUT);keep={s.slide_id for s in siheon}
for i in reversed(range(len(q.slides))):
    if q.slides[i].slide_id not in keep:
        el=q.slides._sldIdLst[i];q.part.drop_rel(el.rId);q.slides._sldIdLst.remove(el)
q.save(HERE/'Siheon - With Uncertainty Bridge.pptx')
result={'output':str(OUTPUT),'siheon_deck':str(HERE/'Siheon - With Uncertainty Bridge.pptx'),'inputs':{k:{x:v[x] for x in ['path','snapshot','sha256']} for k,v in INV.items()},'total':len(p.slides),'visible':len(show),'hidden':len(p.slides)-len(show),'new_bridge_slide_id':bridge.slide_id,'speakers':dict(Counter(r['speaker'] for r in manifest if r['visible'])),'visible_words':sum(r['words'] for r in manifest),'timing_scope':'New draft scripts; prior 14:15 plan is superseded. No measured rehearsal or native PowerPoint playback performed.','changes':changes,'archive_reasons':archive_reasons,'import_records':records,'part_maps':part_maps,'manifest':manifest}
(SUP/'build-manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:result[k] for k in ['output','siheon_deck','total','visible','hidden','speakers','visible_words','timing_scope']},indent=2,ensure_ascii=False))
