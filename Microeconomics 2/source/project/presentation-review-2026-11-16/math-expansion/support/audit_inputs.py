"""Audit actual slide flags and retained math before expanding the show."""
from pathlib import Path
from hashlib import sha256
import json
from pptx import Presentation
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent.parent
paths={'current':ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Formatted.pptx','reconciled':ROOT/'Group Work/A6 Comprehensive Development Deck - Main - Reconciled.pptx'}
allrows={}
for label,path in paths.items():
    p=Presentation(path);rows=[]
    for no,s in enumerate(p.slides,1):
        texts=[];boxes=[]
        for sh in s.shapes:
            if sh.has_text_frame and sh.text.strip():
                texts.append(sh.text);boxes.append({'id':sh.shape_id,'text':sh.text,'box':[round(z/914400,3) for z in [sh.left,sh.top,sh.width,sh.height]]})
            if sh.has_table:
                texts.append('\n'.join(' | '.join(c.text for c in row.cells) for row in sh.table.rows));boxes.append({'id':sh.shape_id,'table':[[c.text for c in row.cells] for row in sh.table.rows],'box':[round(z/914400,3) for z in [sh.left,sh.top,sh.width,sh.height]]})
        title=next((sh.text for sh in s.shapes if sh.has_text_frame and .8<sh.top/914400<1.21 and sh.width>8*914400),'AT&T / Time Warner')
        rows.append({'physical':no,'slide_id':s.slide_id,'hidden':s._element.get('show')=='0','title':title,'text':texts,'shapes':boxes,'notes':s.notes_slide.notes_text_frame.text if s.has_notes_slide else ''})
    allrows[label]={'path':str(path),'sha256':sha256(path.read_bytes()).hexdigest(),'rows':rows}
byid={r['slide_id']:r for r in allrows['current']['rows']}
changed=[]
for r in allrows['reconciled']['rows']:
    if not r['hidden'] and r['slide_id'] in byid and byid[r['slide_id']]['hidden']:
        c=byid[r['slide_id']];changed.append({'slide_id':r['slide_id'],'reconciled_physical':r['physical'],'current_physical':c['physical'],'title':c['title']})
allrows['formerly_visible_now_hidden']=changed
(HERE/'support/input-audit.json').write_text(json.dumps(allrows,indent=2,ensure_ascii=False))
print(json.dumps({'flag_changes':changed,'math_candidates':[{'physical':r['physical'],'slide_id':r['slide_id'],'title':r['title'],'text':r['text']} for r in allrows['current']['rows'] if r['physical'] in [21,24,39,40,54,55,60,61]],'slide_counts':{k:{'total':len(v['rows']),'visible':sum(not r['hidden'] for r in v['rows'])} for k,v in allrows.items() if 'rows' in v}},indent=2,ensure_ascii=False))
