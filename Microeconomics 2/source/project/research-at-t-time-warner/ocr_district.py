from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import os,subprocess,json,hashlib
import pymupdf
R=Path(__file__).resolve().parent
ROOT=R/'tools/ocr/root'
PDF=R/'captures/district-full-download.pdf'
OUT=R/'captures/district-ocr-pages'
OUT.mkdir(exist_ok=True)
def page(i):
 target=OUT/f'p{i+1:03}.txt'
 if target.exists() and len(target.read_text())>150:return i+1,len(target.read_text())
 doc=pymupdf.open(PDF);png=OUT/f'p{i+1:03}.png';doc[i].get_pixmap(matrix=pymupdf.Matrix(2.4,2.4),alpha=False).save(png)
 env=os.environ.copy();env['LD_LIBRARY_PATH']=str(ROOT/'usr/lib/x86_64-linux-gnu');env['OMP_THREAD_LIMIT']='1'
 p=subprocess.run([str(ROOT/'usr/bin/tesseract'),str(png),str(target.with_suffix('')),'--tessdata-dir',str(ROOT/'usr/share/tesseract-ocr/5/tessdata'),'--psm','3'],env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError(p.stderr)
 return i+1,len(target.read_text())
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=6) as ex:result=list(ex.map(page,range(172)))
 assert len(result)==172 and min(n for _,n in result)>150,result
 text='\n\n'.join('=== PHYSICAL PDF PAGE '+str(i)+' ===\n'+(OUT/f'p{i:03}.txt').read_text() for i,_ in result)
 (R/'captures/district-ocr.txt').write_text(text)
 receipt={'method':'local Tesseract 5.5.0 English OCR, source PDF is scan; OCR not verbatim-certified','pages':172,'characters':len(text),'page_lengths':result,'source_sha256':hashlib.sha256(PDF.read_bytes()).hexdigest()}
 (R/'district-ocr-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'pages':172,'characters':len(text),'minimum_page_chars':min(n for _,n in result)}))
