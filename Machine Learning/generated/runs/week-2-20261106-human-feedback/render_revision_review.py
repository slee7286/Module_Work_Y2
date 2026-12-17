"""Render only changed content, corrected glyphs and adjacent layout boundaries."""
from pathlib import Path
import json
import pymupdf

ROOT=Path(__file__).resolve().parent
out=ROOT/'pdf-review/revision'
out.mkdir(parents=True,exist_ok=True)
manifest=[]
needles={'linear':'The class of linear functions','regression':'Here f is the prediction rule','bayes':'classification problem is','saturated':'Supplementary example','code':'I’m just code'}
for artifact in json.loads((ROOT/'generation-report.json').read_text())['compiled']:
    p=Path(artifact['pdf']);doc=pymupdf.open(p);selected=set()
    for label,needle in needles.items():
        hits=[i for i,page in enumerate(doc) if needle in ' '.join(page.get_text().split())]
        if hits:
            selected.add(hits[0])
            if ('Lecture.pdf' in p.name and label in ('linear','regression','bayes','saturated')) or ('Tutorial.pdf' in p.name and label=='code'):
                doc[hits[0]].get_pixmap(matrix=pymupdf.Matrix(1.15,1.15)).save(out/(label+'-detail.png'))
    if not selected:raise AssertionError(p)
    contact=pymupdf.open();sheet=contact.new_page(width=900,height=424*((len(selected)+2)//3))
    for k,i in enumerate(sorted(selected)):
        pix=doc[i].get_pixmap(matrix=pymupdf.Matrix(.5,.5));x,y=(k%3)*300,(k//3)*424
        sheet.insert_image(pymupdf.Rect(x,y,x+300,y+424),stream=pix.tobytes('png'))
        sheet.insert_text((x+3,y+12),str(i+1),fontsize=10,color=(1,0,0))
    target=out/(p.stem+'-contact.png');sheet.get_pixmap().save(target)
    manifest.append({'pdf':str(p),'sampled_physical_pages':[i+1 for i in sorted(selected)],'contact':str(target)})
(ROOT/'pdf-review/revision-sampling.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
