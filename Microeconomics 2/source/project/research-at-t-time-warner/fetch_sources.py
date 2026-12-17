from pathlib import Path
import concurrent.futures,subprocess,json,hashlib
import pymupdf
from html.parser import HTMLParser
R=Path(__file__).resolve().parent
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
  if t in ('p','div','h1','h2','h3','li','br'):self.parts.append('\n')
 def handle_endtag(self,t):
  if t in ('script','style') and self.skip:self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def fetch(item):
 key,url=item;dest=R/'captures';dest.mkdir(exist_ok=True)
 raw=dest/(key+'.raw');p=subprocess.run(['curl','--http1.1','-L','--retry','1','--max-time','100','-A','Mozilla/5.0','-sS','-w','%{http_code}',url,'-o',str(raw)],capture_output=True,text=True)
 data=raw.read_bytes() if raw.exists() else b'';result={'key':key,'url':url,'http':p.stdout,'returncode':p.returncode,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
 try:
  if data.startswith(b'%PDF'):
   pdf=raw.with_suffix('.pdf');raw.replace(pdf);doc=pymupdf.open(pdf);parts=['=== PHYSICAL PDF PAGE '+str(i+1)+' ===\n'+page.get_text() for i,page in enumerate(doc)];text='\n\n'.join(parts);result.update(pages=len(doc),format='pdf')
  else:
   html=raw.with_suffix('.html');raw.replace(html);parser=Text();parser.feed(data.decode('utf-8',errors='replace'));text=''.join(parser.parts);result.update(format='html')
  out=dest/(key+'.txt');out.write_text(text);result.update(text_file=str(out),text_chars=len(text))
 except Exception as e:result['error']=str(e)
 return result
if __name__=='__main__':
 items=json.loads((R/'fetch-list.json').read_text())
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:results=list(e.map(fetch,items))
 (R/'fetch-receipt.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
