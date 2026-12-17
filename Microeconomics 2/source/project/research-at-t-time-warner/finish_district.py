from pathlib import Path
import subprocess,concurrent.futures,hashlib,json
import pymupdf
R=Path(__file__).resolve().parent
u='https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf'
p=R/'captures/district-opinion-retry.pdf';total=8011629;start=p.stat().st_size
ranges=[(i,min(i+599999,total-1)) for i in range(start,total,600000)]
def part(ab):
 a,b=ab;o=R/'captures'/f'district-part-{a}.bin';r=subprocess.run(['curl','--http1.1','-sS','--max-time','100','-r',f'{a}-{b}',u,'-o',str(o)],capture_output=True,text=True);assert r.returncode==0,(ab,r.stderr);assert o.stat().st_size==b-a+1;return o
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:parts=list(ex.map(part,ranges))
raw=p.read_bytes()+b''.join(x.read_bytes() for x in parts);assert len(raw)==total
out=R/'captures/district-complete.pdf';out.write_bytes(raw);d=pymupdf.open(out);assert len(d)==172
text='\n\n'.join('=== PHYSICAL PDF PAGE '+str(i+1)+' ===\n'+x.get_text() for i,x in enumerate(d));(R/'captures/district-complete.txt').write_text(text)
receipt={'url':u,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'pages':len(d),'text_chars':len(text),'method':'resumed complete byte-range download; all ranges validated; matches server Content-Length'}
(R/'district-complete-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
