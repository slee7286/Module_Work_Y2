from pathlib import Path
import hashlib,json
import pymupdf as fitz
from PIL import Image
R=Path(__file__).resolve().parent.parent
O=R/'lecture/figures'; O.mkdir(exist_ok=True)
B=R/'snapshot/source/lectures/2026-10-19_03'
rows=[]
def crop(fn,page,box,name,topic):
 d=fitz.open(B/fn); p=d[page-1]; rect=fitz.Rect(*box)
 out=O/name; p.get_pixmap(matrix=fitz.Matrix(3,3),clip=rect).save(out)
 rows.append(dict(asset='lecture/figures/'+name,source='source/lectures/2026-10-19_03/'+fn,physical_page=page,method='artwork-only vector-page crop',crop_pdf_points=box,topic=topic,sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
def embedded(fn,page,index,name,topic,box=None):
 d=fitz.open(B/fn); item=d[page-1].get_images()[index]; x=item[0]
 pix=fitz.Pixmap(d,x)
 if item[1]: pix=fitz.Pixmap(pix,fitz.Pixmap(d,item[1]))
 from io import BytesIO
 im=Image.open(BytesIO(pix.tobytes('png'))).convert('RGBA')
 if box: im=im.crop(box)
 white=Image.new('RGBA',im.size,'white'); white.alpha_composite(im); im=white.convert('RGB')
 out=O/name; im.save(out)
 rows.append(dict(asset='lecture/figures/'+name,source='source/lectures/2026-10-19_03/'+fn,physical_page=page,method='embedded original artwork',xref=x,crop_pixels=box,topic=topic,sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
for p,n,t in [(30,'cost-shocks.png','identification'),(38,'demand-shocks.png','identification'),(46,'weather-controls.png','controls'),(52,'uber-wedge.png','platform'),(54,'uber-surge.png','platform')]:
 crop('Lecture 3.pdf',p,[230,42,453.54,235],n,t)
embedded('Competition Economics - Market Definition.pdf',10,0,'local-heatmap.png','market-definition')
embedded('Competition Economics - Market Definition.pdf',30,0,'substitute-prices.png','price-correlation')
# Keep only chart artwork, not screenshot prose or reproduced raster captions.
embedded('Lecture 3.pdf',67,0,'uber-rd.png','rd',[90,160,1250,940])
embedded('Lecture 3.pdf',68,0,'uber-thresholds.png','rd',[90,150,1250,810])
embedded('Lecture 3.pdf',69,0,'uber-surplus.png','surplus',[90,150,1250,940])
embedded('Competition Economics - Market Definition.pdf',36,0,'hydrocortisone-prices.png','pharma')
embedded('Competition Economics - Market Definition.pdf',36,1,'hydrocortisone-shares.png','pharma')
(R/'lecture/figure-ledger.json').write_text(json.dumps({'figures':rows,'review':'Source contact sheets cover all 118 physical pages. Individual embedded empirical figures inspected at original resolution; plot crops must also be checked in rendered notes.','omissions':{'Lecture 3 pp. 8–9':'scatter and fitted OLS line explained natively; later identification diagrams retain the core visual contrast','Lecture 3 pp. 24–29, 32–37, 43–45, 53, 56–63':'animation/repeated intermediate states consolidated into final diagram and native reasoning','Market Definition p. 3':'three-pillar schematic converted to native nested bullets','Market Definition p. 13':'flowchart converted to native iterative SSNIP algorithm','Market Definition p. 32':'embedded table transcribed natively, image retained only as audit reference'}},indent=2))
print('prepared',len(rows),'figure assets')
