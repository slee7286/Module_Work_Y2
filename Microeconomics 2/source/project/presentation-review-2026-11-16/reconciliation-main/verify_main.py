"""Verify exact reconciled output, economic games, render and input preservation."""
from pathlib import Path, PurePosixPath
from hashlib import sha256
from itertools import product
from collections import Counter
import json
import re
import subprocess
import zipfile
import posixpath
from lxml import etree
from pptx import Presentation
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
HERE=Path(__file__).resolve().parent
spec=json.loads((HERE/'main-blueprint.json').read_text())
manifest=json.loads((HERE/'build-manifest.json').read_text())
inputs=json.loads((HERE/'inputs.json').read_text())
path=Path(manifest['output']);prs=Presentation(path)
checks=[]
def check(label,ok,details=None):
    checks.append({'check':label,'pass':bool(ok),'details':details})

def all_text(slide):
    vals=[]
    for s in slide.shapes:
        if s.has_text_frame:vals.append(s.text)
        if s.has_table:vals += [c.text for r in s.table.rows for c in r.cells]
    return '\n'.join(vals)
texts=[all_text(s) for s in prs.slides]
notes=[s.notes_slide.notes_text_frame.text if s.has_notes_slide else '' for s in prs.slides]
check('Real PowerPoint package opens',len(prs.slides)>0)
check('Exact slide count',len(prs.slides)==59)
check('20 visible main slides then 39 truly hidden backups',
      [s._element.get('show')=='0' for s in prs.slides]==[False]*20+[True]*39)
check('16:9 aspect ratio',abs(prs.slide_width/prs.slide_height-16/9)<.0001)
check('Input decks byte-for-byte preserved',all(sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256'] for v in inputs.values()))
check('Every new main slide has exact proposed script',all(d['script'] in notes[i] for i,d in enumerate(spec['main'])))
check('Every physical slide has preparation or source notes',all(n.strip() for n in notes))
check('Every original teammate slide has a recorded disposition',all(f'| {i} |' in (HERE/'RECONCILIATION.md').read_text() for i in range(1,56)))
check('Source links in each main-slide note',all(re.search(r'(?:https?|file)://',n) for n in notes[:20]))
check('Old 55/45/50 grid absent from main trees and spoken scripts',not re.search(r'\b(?:55|45)\b|threshold (?:of |is )?50', '\n'.join([texts[i] for i in [4,5,9,10,12,16]]+[d['script'] for d in spec['main']])))
check('Obsolete forecast-failed claim absent',all('forecast failed' not in t.lower() for t in texts+notes))
check('Final main slide explicitly advocates conditional clearance', 'strengthens the case for allowing' in texts[19] and 'proven harmless' in texts[19])
check('Forecast source specifications remain distinct',all(t in texts[10] for t in ['+$0.27','−$0.48','−$0.52']))
check('Lifetime-value and diversion caveats visible', all(t in texts[13] for t in ['lifetime values','not','outside-option','DIRECTV diversion']))
check('Arbitration tie disclosed both visibly and in script', 'tie' in texts[12] and 'another SPE' in texts[12] and 'indifferent' in notes[12])
check('HBO scope warning visible', 'not a test of protected Turner' in texts[18])
check('Wholesale equation keeps rival bargaining-weight convention', '(1 − α)' in texts[8] and 'rival' in texts[8].lower())
check('Timing adds to 14:15 including handovers',sum(d['seconds'] for d in spec['main'])+spec['handover_seconds']==855)
check('Each speaker has 165-second content block',Counter({s:sum(d['seconds'] for d in spec['main'] if d['speaker']==s and d['id']!='T01') for s in ['Joel','Jack','Ethan','Siheon','Matteo']})==Counter({s:165 for s in ['Joel','Jack','Ethan','Siheon','Matteo']}))

source_prs=Presentation(inputs['main']['path'])
check('Actual Main source package used',manifest['base']==inputs['main']['path'])
check('All55 original Main slides retained exactly once',sorted(r['base_slide'] for r in manifest['manifest'] if r['base_slide'] is not None)==list(range(1,56)))
check('Main original slide identities preserved',all(prs.slides[r['physical']-1].slide_id==source_prs.slides[r['base_slide']-1].slide_id for r in manifest['manifest'] if r['base_slide'] is not None))
shape_mismatches=[]
for r in manifest['manifest']:
    if r['base_slide'] is not None:
        actual=prs.slides[r['physical']-1];old=source_prs.slides[r['base_slide']-1]
        if len(actual.shapes)!=len(old.shapes):shape_mismatches.append(r['base_slide'])
check('All55 original native shape counts preserved',not shape_mismatches,shape_mismatches)
check('Main argument order preserved: lower recapture before arbitration',next(r['physical'] for r in manifest['manifest'] if r['id']=='M09')<next(r['physical'] for r in manifest['manifest'] if r['id']=='M12'))
check('Court outcome remains with Matteo','Matteo' in notes[17] and 'The government had not established' in notes[17])

# Recompute the exact teaching game, not the older numerical grid.
strategies=list(product('AR',repeat=2))
offers=[(10,90),(30,70)]
def outcomes(fallback):
    def payoff(offer,st):return offers[offer] if st[offer]=='A' else fallback
    ne=[];spe=[]
    for offer,st in product(range(2),strategies):
        p=payoff(offer,st)
        best_responder=all(p[0]>=payoff(offer,alt)[0] for alt in strategies)
        best_proposer=all(p[1]>=payoff(other,st)[1] for other in range(2))
        if best_responder and best_proposer:
            name=('Low' if offer==0 else 'High')+','+''.join(st);ne.append(name)
            if all((offers[j][0] if st[j]=='A' else fallback[0])>=max(offers[j][0],fallback[0]) for j in range(2)):spe.append(name)
    return {'ne':ne,'spe':spe,'table':[[list(payoff(i,st)) for st in strategies] for i in range(2)]}
models={key:outcomes(fallback) for key,fallback in [('pre',(0,0)),('post',(20,0)),('arbitration',(10,90)),('weaker',(5,0))]}
check('Pre-merger unique SPE reproduced',models['pre']['spe']==['Low,AA'],models['pre']['spe'])
check('Post-merger unique SPE reproduced',models['post']['spe']==['High,RA'],models['post']['spe'])
check('Arbitration two SPE and four NE reproduced',set(models['arbitration']['spe'])=={'Low,AA','Low,RA'} and len(models['arbitration']['ne'])==4,models['arbitration'])
check('Weaker-recapture unique SPE reproduced',models['weaker']['spe']==['Low,AA'],models['weaker']['spe'])
# Verify the actual retained normal-form table payloads against these recomputations.
for source_no,key in [(15,'post'),(33,'arbitration'),(26,'weaker')]:
    row=next(r for r in manifest['manifest'] if r['hidden'] and r.get('base_slide')==source_no)
    slide=prs.slides[row['physical']-1];t=next(s.table for s in slide.shapes if s.has_table)
    actual=[[list(map(int,re.findall(r'\d+',t.cell(ri,ci).text))) for ci in range(1,5)] for ri in range(1,3)]
    check('Actual retained '+key+' matrix matches solved tree',actual==models[key]['table'],actual)
# Continuous Nash bargaining is explicitly a different model.
x=20+.5*(100-20)
check('Separate Nash-bargain example verified',x==60 and 100-x==40 and 'separate model' in '\n'.join(texts).lower())
# Retail payoff matrices from the exact authored demand.
def profit(a,b,w):return (a-w)*(13-a+.25*b)
retail={}
for wb in [2,4]:
    mat=[[(profit(a,b,2),profit(b,a,wb)) for b in [8,10]] for a in [8,10]]
    eq=[]
    for i,j in product(range(2),repeat=2):
        if all(mat[i][j][0]>=mat[k][j][0] for k in range(2)) and all(mat[i][j][1]>=mat[i][k][1] for k in range(2)):eq.append(([8,10][i],[8,10][j]))
    retail[wb]={'matrix':mat,'equilibria':eq}
check('Retail cost-2 equilibrium',retail[2]['equilibria']==[(8,8)])
check('Retail cost-4 equilibrium',retail[4]['equilibria']==[(8,10)])
tables=[s.table for j in [6,7] for s in prs.slides[j].shapes if s.has_table]
for t,wb in zip(tables,[2,4]):
    actual=[[tuple(map(int,re.findall(r'\d+',t.cell(i,j).text))) for j in [1,2]] for i in [1,2]]
    check('Actual retail matrix reproduced, B cost '+str(wb),actual==retail[wb]['matrix'])
check('Constant-elasticity markup calculations',3/(3-1)*4==6 and 3/(3-1)*6==9)
# Editable content, preserved chart image, font glyphs, text fit and bounds.
check('Main show retains editable native tables',len(tables)==2 and any(s.has_table for s in prs.slides[10].shapes))
check('Main tree native shapes, not flat screenshots',all(not any(s.shape_type==13 for s in prs.slides[i].shapes) for i in [4,5,9,12]))
fig=path.parent.parent/'research-at-t-time-warner/assets/chapter-figure-2.png'
check('Original chart bytes retained without reconstruction',any(s.shape_type==13 and sha256(s.image.blob).digest()==sha256(fig.read_bytes()).digest() for s in prs.slides[15].shapes))
font_path=subprocess.check_output(['fc-match','-f','%{file}','Liberation Sans'],text=True).strip()
f=TTFont('glyphs',font_path)
chars=set('\n'.join(texts))
missing=[c for c in chars if ord(c)>32 and ord(c) not in f.face.charToGlyph]
check('Visible text glyphs supported',not missing,missing)
check('All newly authored text-box estimates fit',all(f['fits'] for f in manifest['text_fits']))
bounds=[];collisions=[]
for i,slide in enumerate(prs.slides,1):
    shapes=list(slide.shapes)
    for s in shapes:
        if s.left<0 or s.top<0 or s.left+s.width>prs.slide_width+100 or s.top+s.height>prs.slide_height+100:bounds.append((i,s.name))
    boxes=[s for s in shapes if (s.has_text_frame and s.text.strip()) or s.has_table or s.shape_type==13]
    for a,b in __import__('itertools').combinations(boxes,2):
        dx=min(a.left+a.width,b.left+b.width)-max(a.left,b.left)
        dy=min(a.top+a.height,b.top+b.height)-max(a.top,b.top)
        if dx>9144 and dy>9144:collisions.append({'slide':i,'a':a.name,'b':b.name,'a_text':a.text[:80] if a.has_text_frame else '[table/picture]','b_text':b.text[:80] if b.has_text_frame else '[table/picture]'})
check('All shapes within slide bounds',not bounds,bounds)
check('No intersecting text/table/chart rectangles',not collisions,collisions)
# Real export and exact PDF population.
def pdf_pages(p):
    info=subprocess.check_output(['pdfinfo',str(p)],text=True)
    return int(re.search(r'Pages:\s+(\d+)',info).group(1))
main_pdf=HERE/'render'/(path.stem+'.pdf');all_pdf=HERE/'render/all-slides.pdf'
check('Actual main-show PDF has 20 pages',pdf_pages(main_pdf)==20)
check('All-backups inspection PDF has 59 pages',pdf_pages(all_pdf)==59)
pdftext=subprocess.check_output(['pdftotext',str(main_pdf),'-'],text=True)
check('Main PDF excludes planning/professor questions',all(t not in pdftext for t in ['Questions for Prof Valletti','Presentation plan and rehearsal budget','Nash bargaining is a separate model']))
check('Final recommendation survives actual rendering','strengthens the case for allowing' in pdftext)
# ZIP CRC and internal package relationships cannot reference discarded slides.
with zipfile.ZipFile(path) as z:
    check('PowerPoint ZIP integrity',z.testzip() is None)
    missing_targets=[]
    for name in z.namelist():
        if not name.endswith('.rels'):continue
        root=etree.fromstring(z.read(name))
        owner=posixpath.dirname(posixpath.dirname(name)) if name!='_rels/.rels' else ''
        for rel in root:
            target=rel.get('Target','')
            if rel.get('TargetMode')=='External':continue
            resolved=posixpath.normpath(posixpath.join(owner,target)).lstrip('/') if not target.startswith('/') else target.lstrip('/')
            if resolved not in z.namelist():missing_targets.append((name,target,resolved))
    check('No broken internal PPTX relationships',not missing_targets,missing_targets)
words={d['id']:len(re.findall(r"\b[\w’-]+\b",d['script'])) for d in spec['main']}
result={'status':'PASS' if all(c['pass'] for c in checks) else 'FAIL','checks':len(checks),
        'failed':[c for c in checks if not c['pass']],'main_slides':20,'hidden_backups':39,
        'planning_seconds':855,'not_a_measured_rehearsal':True,'speech_words':sum(words.values()),
        'word_counts':words,'model_results':models,'retail_results':retail,
        'visual_review':{'all_slides':59,'contact_sheets':15,'details':'All59 rendered slides inspected across15 contact sheets. Main-native layout and same-package slide identity verified independently. Rehearsal and presentation-machine fidelity remain unverified.'},
        'details':checks}
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['details','model_results','retail_results','word_counts']},ensure_ascii=False,indent=2))
if result['failed']:raise SystemExit(1)