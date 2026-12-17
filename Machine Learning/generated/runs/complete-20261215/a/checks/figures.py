"""Draw only independent answer sketches. No source PDF is embedded."""
from pathlib import Path
from math import exp, hypot
import pymupdf as pdf
import hashlib
root=Path(__file__).resolve().parents[2]
navy=(0.08,0.15,0.25);teal=(0.01,0.39,0.4); muted=(0.29,0.37,0.46); light=(0.89,0.96,0.96)
def blank(w,h):
 global d,p
 d=pdf.open(); p=d.new_page(width=w,height=h)
def save(s,stem):
 dest=root/s/'figures'/(stem+'.pdf');dest.parent.mkdir(exist_ok=True)
 d.save(dest,deflate=True,garbage=4,no_new_id=True);d.close();check=pdf.open(dest);page=check[0]
 assert all(page.rect.contains(pdf.Rect(w[:4])) for w in page.get_text('words'))
 assert len(page.get_drawings())>4 and not page.get_images()
 page.get_pixmap(matrix=pdf.Matrix(2,2)).save(root/s/'checks'/(stem+'.png'))
 print(dest.name,list(page.rect),hashlib.sha256(dest.read_bytes()).hexdigest());check.close()
def line(a,b,c=navy,w=1,dash=None):p.draw_line(a,b,color=c,width=w,dashes=dash)
def arrow(a,b,c=navy,w=1,stop=0):
 dx=b[0]-a[0];dy=b[1]-a[1];l=hypot(dx,dy);u,v=dx/l,dy/l
 x,y=b[0]-stop*u,b[1]-stop*v
 line(a,(x,y),c,w);p.draw_polyline([(x,y),(x-6*u-2.25*v,y-6*v+2.25*u),(x-6*u+2.25*v,y-6*v-2.25*u)],closePath=True,width=0.3,fill=c,color=c)
def label(x,y,s,fs=12,font='helv',c=navy):
 width=pdf.get_text_length(s,fontname=font,fontsize=fs);p.insert_text((x-width/2,y),s,fontname=font,fontsize=fs,color=c)
def idx(x,y,letter,i):
 label(x-2.5,y,letter,14,'tiit');label(x+3.7,y+3.5,str(i),9,'tiro')
blank(338,153)
arrow((12,126),(320,126));arrow((164,137),(164,6));label(330,130,'z',14,'tiit')
line((12,25),(316,25),muted,0.85,'[4 3] 0');label(153,21,'1');label(156,141,'0');label(147,78,'0.5')
pts=[(164+25*t/40,126-101/(1+exp(-t/40))) for t in range(-240,241)]
p.draw_polyline(pts,color=teal,width=2.4);p.draw_circle((164,75.5),2.75,color=teal,fill=teal)
label(243,69,'sigmoid',12,'heit',teal)
for i in [-4,-2,2,4]:
 x=164+25*i;line((x,123),(x,129));label(x,143,str(i),11)
save('a','a3-sigmoid')
blank(410,140)
for x,s in zip([32,147,262,377],['Inputs','ReLU 1','ReLU 2','Linear']):label(x,15,s,12,'hebo')
cols=[[(x,y) for y in (48,117)] for x in [32,147,262]]+[[(377,82.5)]]
for a,b in zip(cols,cols[1:]):
 for n in a:
  for m in b: arrow(n,m,muted,1.0,18.5)
for k,col in enumerate(cols):
 for i,(x,y) in enumerate(col,1):
  p.draw_circle((x,y),17.5,color=teal,width=1.2,fill=light if k in (1,2) else (1,1,1))
  if k==0: idx(x,y+4,'x',i)
  elif k==3:
   label(x,y+4,'y',16,'tiit');p.draw_polyline([(x-3.2,y-5),(x,y-8),(x+3.2,y-5)],color=navy,width=.8)
  else:
   label(x-2.5,y+4,'h',15,'tiit');label(x+4.5,y+7,str(i),10,'tiro');label(x+4.5,y-3,str(k),10,'tiro')
save('b','b2-network')
blank(395,221)
arrow((13,192),(363,192));arrow((21,200),(21,7)); label(46,16,'F',14,'tiit');idx(377,196,'m',1)
knots=[(104,74),(194,110),(309,64)]
for i,(x,y) in enumerate(knots,1):
 line((x,y),(x,192),muted,.75,'[3 3] 0');p.draw_circle((x,y),2.5,fill=teal,color=teal);idx(x,209,'z',i)
p.draw_polyline([(64,26),*knots,(349,16)],color=teal,width=2.2)
for x,y,s in [(66,55,'-3'),(152,83,'-1'),(245,80,'+1'),(351,47,'+3')]:label(x,y,s,12,'hebo',navy)
save('b','b3-median')
