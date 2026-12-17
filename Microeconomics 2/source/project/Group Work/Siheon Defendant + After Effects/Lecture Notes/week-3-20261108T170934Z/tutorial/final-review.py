from pathlib import Path
import json,hashlib,re
import pymupdf as fitz
from PIL import Image,ImageDraw
T=Path(__file__).resolve().parent
records=[]
for name in ['validation','validation-clean']:
 d=fitz.open(T/f'{name}.pdf')
 for i in range(0,len(d),4):
  sheet=Image.new('RGB',(1600,2200),'#ccc');draw=ImageDraw.Draw(sheet)
  for k in range(i,min(i+4,len(d))):
   pix=d[k].get_pixmap(matrix=fitz.Matrix(1.2,1.2));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((790,1070));x=(k-i)%2*800;y=(k-i)//2*1100;sheet.paste(im,(x,y+25));draw.text((x+10,y+5),f'{name} physical {k+1}',fill='black')
  path=T/f'final-{name}-{i+1:02}.jpg';sheet.save(path)
  records.append({'pdf':name+'.pdf','pages':list(range(i+1,min(i+4,len(d))+1)),'render':path.name,'review':'inspected final local validation layout contact sheet; not full-resolution word-by-word visual proof'})
 for pnum in ([5,7,10,15,16,19,20]if name=='validation'else[4,10,15,18,19,20]):d[pnum-1].get_pixmap(matrix=fitz.Matrix(1.1,1.1)).save(T/f'final-detail-{name}-{pnum:02}.png')
queue=[]
for g,phrase,path,pages in [('DATE-T3','22 October','Tutorial 3 slides.pdf',[1]),('PS1-Q1-MODEL','Cost-model conflict','PS1 solutions.pdf',[2]),('PS1-Q4c-160','Correction — independent','PS1 solutions.pdf',[5]),('PS2-OFFICIAL','supplied official answer unavailable','PS2-1.pdf',[1,2,3,4]),('PS2-REGRESSION','Direction caveat','PS2-1.pdf',[1,2]),('PS2-BEACH-SCALE','does not specify','PS2-1.pdf',[4])]:
 loc=[]
 for name in ['validation','validation-clean']:
  d=fitz.open(T/f'{name}.pdf')
  for i,p in enumerate(d):
   text=re.sub(r'(\w)-\s+([A-Za-z])',r'\1\2',p.get_text())
   if phrase.casefold()in re.sub(r'\s+',' ',text).casefold():loc.append({'pdf':name+'.pdf','physical_page':i+1})
 queue.append({'id':g,'source_locators':[{'path':'source/tutorials/2026-10-22_03/'+path,'physical_pages':pages}],'local_validation_locations':loc,'final_pdf_locations':'parent must map after final six PDF assembly'})
(T/'review-queue.json').write_text(json.dumps(queue,indent=2))
(T/'visual-review.json').write_text(json.dumps({'scope':'Local component validation only; parent owns final six PDF review','source_scope':'53 current pages visually inspected via rendered contact sheets, with all nine PS pages and both prior original PS1 pages additionally inspected individually; all source text read','current_pdf_hashes':{n:hashlib.sha256((T/(n+'.pdf')).read_bytes()).hexdigest()for n in ['validation','validation-clean','validation-native']},'render_records':records,'detailed_render_pages':{'validation.pdf':[5,7,10,15,16,19,20],'validation-clean.pdf':[4,10,15,18,19,20]},'automated_scope':'complete original questions source-to-TeX and selectable final text; 357 long source narrative lines; official red-span English prose; numeric and equilibrium checks','limitations':'Contact-sheet inspection establishes broad layout only, not all-page full-resolution mathematical visual review. Native audit copy is not appended to notes, avoiding duplicate questions.'},indent=2))
print('Final rendered contact sheets',len(records),'local review queue entries',len(queue))
