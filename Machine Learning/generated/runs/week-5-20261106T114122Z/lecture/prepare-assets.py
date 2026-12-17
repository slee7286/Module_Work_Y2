from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import fitz,json
R=Path(__file__).resolve().parent.parent
O=R/'lecture';(O/'figures').mkdir(exist_ok=True)
pages=[12,20,21,30,40,48,51,54,55,56,57,58,59,60,65,72,73,76,77,78,79,81,82,83,84,85,86,88,89]
for k in range(0,len(pages),9):
 batch=pages[k:k+9];sheet=Image.new('RGB',(1500,3*330),'white');d=ImageDraw.Draw(sheet)
 for j,p in enumerate(batch):
  im=Image.open(R/f'source-renders/lecture5_sol/p{p:03}.png');im.thumbnail((495,305));x=(j%3)*500;y=(j//3)*330;sheet.paste(im,(x,y+22));d.text((x+8,y+3),f'Physical p.{p}',fill='black')
 sheet.save(O/f'source-contact-{k//9+1}.jpg')
doc=fitz.open(R/'snapshot/source/lectures/2026-11-02_05/lecture5_sol.pdf')
crops={12:(72,48,361,181),20:(128,45,320,229),21:(136,43,318,226),30:(63,58,386,219),40:(105,57,350,180),48:(112,45,333,181),51:(63,42,320,212),54:(93,45,358,236),55:(93,45,358,236),56:(93,45,358,236),57:(93,45,358,236),58:(113,53,352,232),59:(113,53,352,232),60:(113,53,352,232),79:(108,40,345,244),86:(155,49,294,170)}
figs=[]
for p,rect in crops.items():
 out=O/'figures'/f'lecture-p{p:03}.png'
 if p!=79:
  # Recover the artwork image itself, avoiding clipped labels/axes and page furniture.
  import io
  blocks=[b for b in doc[p-1].get_text('dict')['blocks'] if b['type']==1]
  block=max(blocks,key=lambda b:(b['bbox'][2]-b['bbox'][0])*(b['bbox'][3]-b['bbox'][1]))
  rect=list(block['bbox'])
  image=Image.open(io.BytesIO(block['image'])).convert('RGBA')
  if block.get('mask'):
   image.putalpha(Image.open(io.BytesIO(block['mask'])).convert('L'))
  white=Image.new('RGBA',image.size,'white');white.alpha_composite(image)
  white.convert('RGB').save(out)
  acquisition='exact embedded artwork image, re-encoded PNG; no source-page text'
 else:
  doc[p-1].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(rect)).save(out)
  acquisition='vector artwork-only PDF crop including original legend'
 figs.append({'id':f'fig-p{p:03}','source':'source/lectures/2026-11-02_05/lecture5_sol.pdf','physical_page':p,'crop_pdf_points':rect,'asset':str(out.relative_to(R)),'kind':acquisition})
(O/'figure-ledger.json').write_text(json.dumps(figs,indent=2))
print(f'Contact sheets and {len(figs)} artwork crops created; no source modification.')
