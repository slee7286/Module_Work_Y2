from pathlib import Path
import json
from PIL import Image,ImageDraw
import pymupdf as fitz
T=Path(__file__).resolve().parent
review=[]
for edition in ['clean','full']:
    d=fitz.open(T/f'audit-{edition}.pdf')
    for i,page in enumerate(d):
        pix=page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False)
        pix.save(T/f'review-{edition}-{i+1:02}.png')
        text=page.get_text()
        review.append({'edition':edition,'physical_page':i+1,'first_text':text[:170],'last_text':text[-200:],'render':f'tutorial/review-{edition}-{i+1:02}.png'})
    for start in range(0,len(d),4):
        canvas=Image.new('RGB',(1500,2160),'white'); draw=ImageDraw.Draw(canvas)
        for k in range(min(4,len(d)-start)):
            p=T/f'review-{edition}-{start+k+1:02}.png';im=Image.open(p);im.thumbnail((740,1040))
            x=k%2*750;y=k//2*1080;canvas.paste(im,(x,y+30));draw.text((x+8,y+5),f'{edition} physical page {start+k+1}',fill='black')
        canvas.save(T/f'layout-{edition}-{start//4+1}.jpg')
(T/'rendered-page-index.json').write_text(json.dumps(review,indent=2))
print('all clean/full PDF pages rendered; contact sheets saved')
for ed in ['clean','full']:
    p=T/f'audit-{ed}.log'
    print(ed,[line for line in p.read_text().splitlines() if any(x in line for x in ['Overfull','Underfull','Missing character','Font Warning'])])
