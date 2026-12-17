"""Read the current compressed deck and isolate Siheon's actual visible section."""
from pathlib import Path
from hashlib import sha256
import json,re
from pptx import Presentation
ROOT=Path(__file__).resolve().parents[2];PROJECT=ROOT.parent
source=PROJECT/'Group Work/A6 Comprehensive Development Deck - Compressed.pptx'
p=Presentation(source);rows=[]
for i,s in enumerate(p.slides,1):
    note=s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''
    if s._element.get('show')=='0' or not re.search(r'^Presenter:\s*Siheon\s*$',note,re.M):continue
    text=[]
    for sh in s.shapes:
        if sh.has_text_frame and sh.text.strip():text.append(sh.text)
        if sh.has_table:text += [' | '.join(c.text for c in row.cells) for row in sh.table.rows]
    headings=[sh.text for sh in s.shapes if sh.has_text_frame and sh.text.strip() and .7<sh.top/914400<1.8]
    rows.append({'physical':i,'title':headings[0] if headings else text[0],'text':text,'notes':note})
assert len(rows)==5 and [r['physical'] for r in rows]==[16,17,18,19,20], 'Check the current slide ownership before authoring.'
data={'source':str(source),'sha256':sha256(source.read_bytes()).hexdigest(),'slides':rows}
Path(__file__).with_name('siheon-slides.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
print(json.dumps({'source':str(source),'slides':[{'physical':r['physical'],'title':r['title'],'text':r['text']} for r in rows]},indent=2,ensure_ascii=False))
