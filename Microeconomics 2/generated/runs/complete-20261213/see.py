"""Make a review sheet from selected physical pages; use 1-based indices."""
from pathlib import Path as P
import os,sys,pymupdf as f
from PIL import Image,ImageDraw
r=P(__file__).resolve().parent
folder,edition,view,*pages=sys.argv[1:];d=f.open(r/folder/('Microeconomics_2_Complete'+('_FULL' if edition=='full' else '')+'.pdf'))
which=[int(p) if int(p)>0 else len(d)+int(p)+1 for p in pages];cols=min(3,len(which));z=Image.new('RGB',(cols*490,713*((len(which)+cols-1)//cols)),(220,225,227));a=ImageDraw.Draw(z)
for i,j in enumerate(which):
    p=d[j-1];pm=p.get_pixmap(matrix=f.Matrix(.81,.81));u=i%cols*490;v=i//cols*713;a.text((u+4,v+2),str(j),fill='black');z.paste(Image.frombytes('RGB',(pm.width,pm.height),pm.samples),(u+2,v+18))
save=P(os.environ['TMPDIR'])/'micro2-review'/(view+'.png');save.parent.mkdir(exist_ok=True);z.save(save);print(save)
