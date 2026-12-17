from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[1]
doc=pymupdf.open(root/'snapshot/source/tutorials/2026-10-08_01/Tutorial 1, numpy cheatsheet, problem sheet 0.pdf')
for start,end in [(1,15),(16,26),(27,33)]:
    out=Image.new('RGB',(1400,((end-start+2)//2)*220),'white')
    draw=ImageDraw.Draw(out)
    for k,n in enumerate(range(start,end+1)):
        p=doc[n-1]; r=p.rect
        im=p.get_pixmap(matrix=pymupdf.Matrix(2,2),clip=pymupdf.Rect(0,r.height*.19,r.width*.36,r.height*.70))
        pic=Image.frombytes('RGB',[im.width,im.height],im.samples).convert('RGB'); pic.thumbnail((680,195))
        x=(k%2)*700;y=(k//2)*220
        out.paste(pic,(x,y+20));draw.text((x,y),f'Poll {n}',fill='black')
    out.save(root/f'tutorial/code-panels-{start}-{end}.png')
