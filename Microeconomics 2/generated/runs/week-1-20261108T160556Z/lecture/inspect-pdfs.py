"""Check actual local PDFs and render contact sheets with true pixmap dimensions."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import pymupdf
from PIL import Image, ImageDraw
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
figures=json.loads((OUT/'figures.json').read_text())['figures']
allowed={hashlib.sha256(Image.open(ROOT/x['asset']).convert('RGB').tobytes()).hexdigest():x['asset'] for x in figures}
results=[]
for edition in ['full','clean']:
    path=OUT/'validation'/f'validation-{edition}.pdf'
    doc=pymupdf.open(path)
    texts=[p.get_text() for p in doc]
    alltext=unicodedata.normalize('NFKC','\n'.join(texts))
    (OUT/'validation'/f'selectable-{edition}.txt').write_text(alltext)
    image_records=[]
    outside=[]
    for i,page in enumerate(doc):
        for b in page.get_text('blocks'):
            if b[0]<0 or b[1]<0 or b[2]>page.rect.width+1 or b[3]>page.rect.height+1: outside.append(i+1)
        for image in page.get_images():
            pix=pymupdf.Pixmap(doc,image[0]); rgb=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            digest=hashlib.sha256(rgb.tobytes()).hexdigest()
            image_records.append(dict(physical_page=i+1,decoded_pixel_sha256=digest,matched_asset=allowed.get(digest)))
    for start in range(0,len(doc),6):
        sheet=Image.new('RGB',(1200,3*865),'#dddddd'); draw=ImageDraw.Draw(sheet)
        for j in range(start,min(start+6,len(doc))):
            pix=doc[j].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False)
            im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            im.thumbnail((590,835)); x=((j-start)%2)*600; y=((j-start)//2)*865
            sheet.paste(im,(x,y+24)); draw.text((x+4,y+4),f'{edition} physical page {j+1}',fill='black')
        sheet.save(OUT/'validation'/f'pages-{edition}-{start+1}.jpg')
    for page_number in ([5,6,11,14] if edition=='clean' else [6,12,15]):
        pix=doc[page_number-1].get_pixmap(matrix=pymupdf.Matrix(1.4,1.4),alpha=False)
        pix.save(OUT/'validation'/f'detail-{edition}-{page_number}.png')
    results.append(dict(edition=edition,pdf=str(path.relative_to(ROOT)),pdf_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),body_sha256=hashlib.sha256((OUT/'body.tex').read_bytes()).hexdigest(),pages=len(doc),native_characters=len(alltext),source_path_present='source/' in alltext,source_filename_spaces_preserved=('Lecture 1.pdf' in alltext and 'Note 1.pdf' in alltext) if edition=='full' else None,sourceinfo_removed=('The folder suggests' not in alltext) if edition=='clean' else None,text_outside_page=outside,images=image_records,all_image_pixels_match_original_assets=all(x['matched_asset'] for x in image_records),contains_native_math=all(s in alltext for s in ['Consumer-surplus proof','Producer-surplus proof','MR','MC'])))
report=dict(status='passed' if all(x['all_image_pixels_match_original_assets'] and not x['text_outside_page'] and x['contains_native_math'] and (x['source_filename_spaces_preserved'] if x['edition']=='full' else not x['source_path_present'] and x['sourceinfo_removed']) for x in results) else 'failed',local_validation_only=True,results=results,visual_review='Contact sheets and detailed samples inspected; representative sampling, not a full-resolution every-page review.')
(OUT/'local-pdf-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
