from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import pymupdf as fitz
R=Path(__file__).resolve().parent.parent
O=R/'lecture'; (O/'review').mkdir(exist_ok=True)
for stem in ['Lecture 5','Algorithmic Pricing']:
 d=fitz.open(R/'snapshot/source/lectures/2026-11-02_05'/f'{stem}.pdf')
 for start in range(0,len(d),8):
  sheet=Image.new('RGB',(1600,4*480),'white'); draw=ImageDraw.Draw(sheet)
  for j,p in enumerate(list(d)[start:start+8]):
   pix=p.get_pixmap(matrix=fitz.Matrix(1,1)); im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
   im.thumbnail((790,450)); x=(j%2)*800;y=(j//2)*480
   sheet.paste(im,(x,y+25));draw.text((x+10,y+5),f'{stem} page {start+j+1}',fill='black')
  sheet.save(O/'review'/f'{stem}-{start+1:02}.jpg')
 print(stem,len(d),[(i+1,len(p.get_images())) for i,p in enumerate(d) if p.get_images()])
