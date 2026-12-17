"""Render all private lecture preview pages and map LaTeX labels to physical pages."""
from pathlib import Path
import json,re
import pymupdf
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;D=O/'preview-review';D.mkdir(exist_ok=True)
doc=pymupdf.open(O/'lecture-preview.pdf');names=doc.resolve_names()
aux=(O/'lecture-preview.aux').read_text();mapping={}
for label,num,page,heading,anchor in re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]+)\}\{([^}]+)\}\{([^}]*)\}\{([^}]+)\}',aux):
 if label.startswith('lec5:') and anchor in names:
  mapping[label]={'physical_page':names[anchor]['page']+1,'printed_page':page,'anchor':anchor}
(O/'preview-page-map.json').write_text(json.dumps(mapping,indent=2))
queue=json.loads((O/'review-gaps.json').read_text())
for item in queue:
 item['preview_pdf']='lecture/lecture-preview.pdf'
 item['preview_physical_page']=mapping.get(item['target_label'],{}).get('physical_page')
(O/'review-gaps.json').write_text(json.dumps(queue,indent=2)+'\n')
for p in range(len(doc)):
 doc[p].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(D/f'p{p+1:03}.png')
for start in range(0,len(doc),9):
 sheet=Image.new('RGB',(1500,3*740),'#dddddd');draw=ImageDraw.Draw(sheet)
 for j in range(min(9,len(doc)-start)):
  im=Image.open(D/f'p{start+j+1:03}.png');im.thumbnail((490,705));x=j%3*500;y=j//3*740;sheet.paste(im,(x,y+24));draw.text((x+8,y+5),f'physical preview p.{start+j+1}',fill='black')
 sheet.save(D/f'contact-{start//9+1}.jpg')
(O/'lecture-preview.extracted.txt').write_text('\n\n'.join(f'=== PHYSICAL PAGE {i+1} ===\n'+p.get_text() for i,p in enumerate(doc)))
print(json.dumps({'preview_pages':len(doc),'mapped_labels':len(mapping),'warnings':{'overfull':len(re.findall('Overfull', (O/'lecture-preview.log').read_text())),'missing_glyphs':len(re.findall('Missing character:',(O/'lecture-preview.log').read_text()))},'label_pages':mapping},indent=2))
