from pathlib import Path
import pymupdf as f, math, csv
root=Path.cwd().parent
navy=(.08,.18,.3); teal=(.005,.40,.43);red=(.75,.26,.09);pale=(.87,.91,.93);grey=(.34,.42,.48);mint=(.90,.97,.96);rose=(1,.94,.91)
def sheet(w,h):
 global doc,pg
 doc=f.open();pg=doc.new_page(width=w,height=h)
def label(x,y,s,fs=11,c=navy,align='center',b=False):
 face='hebo' if b else 'helv';w=f.get_text_length(s,fontname=face,fontsize=fs); x-=w*({'center':.5,'left':0,'right':1}[align]);assert 0<=x and x+w<=pg.rect.width,(s,x,w,pg.rect);pg.insert_text((x,y),s,fontname=face,fontsize=fs,color=c)
def line(a,b,c=navy,w=1):pg.draw_line(a,b,color=c,width=w)
def arrow(x1,x2,y,c=grey):
 line((x1,y),(x2,y),c,1.2);line((x2-4,y-3),(x2,y),c,1.2);line((x2-4,y+3),(x2,y),c,1.2)
def publish(n,filename):
 t=root/f't{n}';(t/'figures').mkdir(exist_ok=True);doc.save(t/'figures'/f'{filename}.pdf',garbage=4,deflate=True);pg.get_pixmap(matrix=f.Matrix(1.45,1.45)).save(t/'review'/f'{filename}.png');print(filename,pg.rect,len(pg.get_text()));doc.close()
def axes(x,y,w,h,xa,xb,ya,yb,xlab,ylab,title):
 X=lambda a:x+w*(a-xa)/(xb-xa);Y=lambda a:y+h*(yb-a)/(yb-ya)
 label(x,y-15,title,12,navy,'left',True)
 for a,name in ylab:
  line((x,Y(a)),(x+w,Y(a)),pale,.8);label(x-7,Y(a)+3,name,10,grey,'right')
 for a in xlab:
  line((X(a),y+h),(X(a),y+h+4),grey,.7);label(X(a),y+h+16,str(a),10,grey)
 line((x,y),(x,y+h),grey,.7);line((x,y+h),(x+w,y+h),grey,.7)
 if xa<0<xb: line((X(0),y),(X(0),y+h),pale,.8)
 return X,Y
def curve(X,Y,zs,c,pts=False):
 coords=[(X(x),Y(y)) for x,y in zs];pg.draw_polyline(coords,color=c,width=1.7)
 if pts:
  for pt in coords:pg.draw_circle(pt,1.6,color=c,fill=c,width=.25)

def key(x,y,text,c):line((x,y-4),(x+19,y-4),c,2.3);label(x+25,y,text,10.5,c,'left',True)
rows=list(csv.DictReader((root/'t8/review/timings.csv').open()))
sheet(540,226)
for j in (0,1):
 x=46+268*j;ya,yb=((-8,2) if j==0 else (-1,7.2));yl=([(i,'1e'+str(i) if i else '1') for i in range(-8,3,2)] if j==0 else [(0,'1'),(2,'100'),(4,'10k'),(6,'1e6')]);title=['Seconds per call','Ratio: recursive / iterative'][j];X,Y=axes(x,31,210,142,1,40,ya,yb,[1,10,20,30,40],yl,title)
 for col,c in ([('tree_s',red),('table_s',teal)] if not j else [('ratio',navy)]):curve(X,Y,[(int(r['n']),math.log10(float(r[col]))) for r in rows],c,True)
 label(x+220,179,'n',10,grey,'left')
key(47,214,'Recursive',red);key(148,214,'Iterative table',teal);label(417,214,'Logarithmic vertical scales',10.5,grey)
publish(8,'ps7-timings')
sig=lambda z:1/(1+math.exp(-z));grid=[i/50 for i in range(-250,251)]
for n,fn,title,second in [(8,'ps7-activations','Activation value','ReLU'),(9,'ps8-saturation','Sigmoid and its local slope','Derivative')]:
 sheet(438,185);X,Y=axes(32,30,389,126,-5,5,0,5 if n==8 else 1,[-5,-4,-3,-2,-1,0,1,2,3,4,5],[(v,str(v)) for v in ([0,1,2,3,4,5] if n==8 else [0,.25,.5,.75,1])],title)
 curve(X,Y,[(z,sig(z)) for z in grid],teal);curve(X,Y,[(z,max(z,0) if n==8 else sig(z)*(1-sig(z))) for z in grid],red)
 key(238,15,'Sigmoid',teal);key(333,15,second,red);label(431,172,'z',10,grey)
 publish(n,fn)
sheet(556,90)
for k,(a,b,c) in enumerate([('Input','5 features','x'),('Layer 1','5 to 5','ReLU'),('Layer 2','5 to 4','Sigmoid'),('Layer 3','4 to 3','ReLU'),('Layer 4','3 to 5','Sigmoid'),('Output','5 to 1','ReLU')]):
 x=40+95*k;col=teal if k in (2,4) else (red if k else navy);bg=mint if col==teal else (rose if k else pale)
 pg.draw_rect((x-38,5,x+38,84),color=col,fill=bg,width=.75);label(x,23,a,12,col,b=True);label(x,45,b,11);label(x,68,c,11,col,b=True)
 if k<5:arrow(x+41,x+54,45)
publish(9,'ps8-layers')
sheet(499,181)
for x,name in [(40,'Input'),(174,'Hidden 1'),(310,'Hidden 2'),(455,'Output')]:label(x,15,name,12,navy,b=True)
for x,X in [(40,174),(174,310)]:
 for i,y in enumerate([59,138]):
  for j,Y in enumerate([59,138]):
   line((x+30,y),(X-30,Y),teal if (j==0 and (not i or x==40)) else (.73,.79,.83),1.6 if j==0 and (not i or x==40) else 1)
for y in [59,138]:line((340,y),(425,98),teal if y==59 else (.73,.79,.83),1.6 if y==59 else 1)
for x,y,t,s in [(40,59,'x1','1'),(40,138,'x2','2'),(174,59,'z = 3','h = 3'),(174,138,'z = -1','h = 0'),(310,59,'z = 3','h = 3'),(310,138,'z = -1','h = 0'),(455,98,'linear','6')]:
 inactive=s=='h = 0';c=grey if inactive else teal
 pg.draw_rect((x-30,y-21,x+30,y+21),color=c,fill=pale if inactive else mint,width=.8);label(x,y-4,t,11,c);label(x,y+12,s,12,c,b=True)
label(310,175,'bias = -4',10,grey);label(379,59,'weight 2',10,teal);label(379,143,'weight 1',10,grey)
publish(8,'ps7-forward')
