from pathlib import Path
from PIL import Image, ImageDraw
import pymupdf as fitz
r=Path(__file__).resolve().parent.parent
t=r/'tutorial'
files=[*sorted((r/'source-renders/PS3').glob('*.png')),*sorted((r/'source-renders/Tutorial 4 - slides').glob('*.png'))]
for start in range(0,len(files),6):
    canvas=Image.new('RGB',(1600,1560),'white'); d=ImageDraw.Draw(canvas)
    for k,p in enumerate(files[start:start+6]):
        im=Image.open(p); im.thumbnail((790,490)); x=(k%2)*800; y=(k//2)*520
        canvas.paste(im,(x,y+25)); d.text((x+10,y+3),f'{p.parent.name} {p.stem}',fill='black')
    canvas.save(t/f'source-contact-{start//6+1}.jpg')
print(f'{len(files)} source pages; 8 contact sheets')
