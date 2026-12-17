"""Inventory actual revised speaker decks and the integrated base without editing inputs."""
from pathlib import Path
from hashlib import sha256
import json,re,shutil
from pptx import Presentation
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';PROJECT=HERE.parent.parent
paths={'base':PROJECT/'Group Work/A6 Comprehensive Development Deck - Compressed.pptx','ethan':PROJECT/'Ethan - Defendant Layout Experiment.pptx','siheon':PROJECT/'Siheon-Final.pptx'}
def shapes(shapes_):
    for sh in shapes_:
        yield sh
        if sh.shape_type==6:yield from shapes(sh.shapes)
def text(slide):
    out=[]
    for sh in shapes(slide.shapes):
        if sh.has_text_frame and sh.text.strip():out.append(sh.text)
        if sh.has_table:out.extend(' | '.join(c.text for c in r.cells) for r in sh.table.rows)
    return out
result={}
for key,path in paths.items():
    deck=Presentation(path);rows=[]
    for i,s in enumerate(deck.slides,1):
        notes=s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
        owner=re.search(r'^Presenter:\s*([^\n]+)',notes,re.M)
        rows.append({'physical':i,'slide_id':s.slide_id,'visible':s._element.get('show')!='0','speaker':owner.group(1).strip() if owner else None,'text':text(s),'notes':notes,'shape_types':[int(sh.shape_type) for sh in shapes(s.shapes)],'fonts':sorted({run.font.name for sh in shapes(s.shapes) if sh.has_text_frame for p in sh.text_frame.paragraphs for run in p.runs if run.font.name})})
    target=SUP/'inputs'/path.name;target.parent.mkdir(exist_ok=True);shutil.copy2(path,target)
    result[key]={'path':str(path),'snapshot':str(target),'sha256':sha256(path.read_bytes()).hexdigest(),'width':deck.slide_width,'height':deck.slide_height,'slides':rows}
(SUP/'input-inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps({k:{**{x:v[x] for x in ['path','width','height']},'total':len(v['slides']),'visible':[{'physical':r['physical'],'id':r['slide_id'],'speaker':r['speaker'],'text':r['text'],'notes':r['notes'][:1000],'fonts':r['fonts'],'shape_types':r['shape_types']} for r in v['slides'] if r['visible']]} for k,v in result.items()},indent=2,ensure_ascii=False))
