"""Render representative layouts and mathematics, not regenerate prose."""
from pathlib import Path
import json
import unicodedata
import pymupdf

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'pdf-review/final'
OUT.mkdir(parents=True,exist_ok=True)
report=[]
needles={'gradient':'Cauchy','newton':'Lipschitz','kkt':'dual attainment','sensitivity':'marginal',
         'noise':'shifted','code':'import numpy','curse':'Binomial','poll':'Classroom question 7'}
for item in json.loads((ROOT/'generation-report.json').read_text())['compiled']:
    path=Path(item['pdf'])
    with pymupdf.open(path) as doc:
        texts=[' '.join(unicodedata.normalize('NFKC',p.get_text()).split()) for p in doc]
        selected=sorted(set([0,1,2,len(doc)//4,len(doc)//2,3*len(doc)//4,len(doc)-3,len(doc)-2,len(doc)-1]))
        selected=[i for i in selected if 0<=i<len(doc)]
        contact=pymupdf.open();sheet=contact.new_page(width=1080,height=510*((len(selected)+2)//3))
        for k,i in enumerate(selected):
            pix=doc[i].get_pixmap(matrix=pymupdf.Matrix(.65,.65));x,y=(k%3)*360,(k//3)*510
            sheet.insert_image(pymupdf.Rect(x,y,x+360,y+510),stream=pix.tobytes('png'))
            sheet.insert_text((x+5,y+14),f'Physical p.{i+1}',fontsize=10,color=(1,0,0))
        target=OUT/(path.stem+'-contact.png');sheet.get_pixmap().save(target)
        details=[]
        if path.parent.name in ('lecture','tutorial') and item['edition']=='clean':
            for label,needle in needles.items():
                hits=[i for i,t in enumerate(texts) if i>=2 and needle.casefold() in t.casefold()]
                if not hits:continue
                # The middle occurrence avoids cover/contents; record every hit for audit.
                idx=hits[0] if label=='newton' else hits[-1] if label=='curse' else hits[len(hits)//2]
                detail=OUT/(path.parent.name+'-'+label+'-detail.png')
                doc[idx].get_pixmap(matrix=pymupdf.Matrix(1.65,1.65),alpha=False).save(detail)
                details.append({'label':label,'page':idx+1,'all_hit_pages':[i+1 for i in hits],'image':str(detail)})
        report.append({'pdf':str(path),'sampled_physical_pages':[i+1 for i in selected],'contact':str(target),'details':details})
(ROOT/'pdf-review/sampling.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
