"""Render selected physical pages for manual review in private scratch."""
from assemble import r,name,os,sys,P
import pymupdf as f
from PIL import Image,ImageDraw
build,edition,key,*numbers=sys.argv[1:];d=f.open(r/build/'publication'/(name+('_FULL' if edition=='full' else '')+'.pdf')); pages=[int(x) if int(x)>0 else len(d)+1+int(x) for x in numbers];cols=2 if len(pages)<=4 else 3
width=int(os.getenv('PX','505')); height=int(width*1.42)+19; canvas=Image.new('RGB',(cols*(width+2),height*((len(pages)+cols-1)//cols)),'#e3e8ec');dr=ImageDraw.Draw(canvas)
for n,i in enumerate(pages):
 pg=d[i-1];q=width/pg.rect.width; pix=pg.get_pixmap(matrix=f.Matrix(q,q));x=n%cols*(width+2);y=n//cols*height;canvas.paste(Image.frombytes('RGB',(pix.width,pix.height),pix.samples),(x,y+16));dr.text((x+6,y),str(i),fill='black')
canvas.save(P(os.environ['TMPDIR'])/'cf-review'/(key+'.png'))
