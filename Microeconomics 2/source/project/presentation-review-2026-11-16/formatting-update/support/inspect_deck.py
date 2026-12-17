"""Read-only inventory of the current deck before the formatting pass."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,re
from pptx import Presentation
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent.parent
BASE=ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Outcome Update.pptx'
p=Presentation(BASE);rows=[];fonts=Counter()
def shapes(container):
    for s in container:
        yield s
        if s.shape_type==6:yield from shapes(s.shapes)
for i,s in enumerate(p.slides,1):
    row={'physical':i,'slide_id':s.slide_id,'hidden':s._element.get('show')=='0','shapes':[],'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''}
    for sh in shapes(s.shapes):
        item={'id':sh.shape_id,'name':sh.name,'type':str(sh.shape_type),'box':[round(x/914400,3) for x in (sh.left,sh.top,sh.width,sh.height)]}
        if sh.has_text_frame:
            item['text']=sh.text;item['style']=[]
            for pa in sh.text_frame.paragraphs:
                for r in pa.runs:
                    size=r.font.size.pt if r.font.size else None;fonts[(r.font.name,size)]+=1
                    item['style'].append({'font':r.font.name,'size':size,'bold':r.font.bold})
        if sh.has_table:item['table']=[[c.text for c in row.cells] for row in sh.table.rows]
        row['shapes'].append(item)
    rows.append(row)
result={'base':str(BASE),'sha256':sha256(BASE.read_bytes()).hexdigest(),'width':p.slide_width/914400,'height':p.slide_height/914400,'slides':rows}
(HERE/'support/input-inventory.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
for row in rows:
    summary={k:v for k,v in row.items() if k not in ['shapes','notes']}
    summary['texts']=[{'id':s['id'],'box':s['box'],'text':s.get('text',s.get('table')),'sizes':sorted({x['size'] for x in s.get('style',[]) if x['size']})} for s in row['shapes'] if s.get('text') or s.get('table')]
    if row['physical']<=20:print(json.dumps(summary,ensure_ascii=False))
    else:
        summary['texts']=[s for s in summary['texts'] if re.search(r'Joel|Jack|Ethan|Siheon|Matteo|\b[TBMSR]\d{2}\b|\d+\s*/\s*55',str(s['text']))];print(json.dumps(summary,ensure_ascii=False))
print('FONTS',fonts)
