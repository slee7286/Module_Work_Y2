"""Public-source retrieval, with bounded unique-URL log and raw retention."""
import datetime
import hashlib
import html.parser
import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
SCRIPT = '/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'

class TextParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0; self.links=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag in ('script','style','noscript'): self.skip+=1
        if tag in ('p','div','section','article','h1','h2','h3','h4','li','br','tr'): self.parts.append('\n')
        if tag == 'a' and 'href' in attrs: self.links.append(attrs['href'])
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript') and self.skip: self.skip-=1
        if tag in ('p','div','section','article','h1','h2','h3','h4','li','tr'): self.parts.append('\n')
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)

def fetch(url,title,stem):
    (ROOT/'sources').mkdir(exist_ok=True)
    log=ROOT/'fetch-attempts.json'
    attempts=json.loads(log.read_text()) if log.exists() else []
    if any(a['url']==url for a in attempts): raise ValueError('URL already attempted')
    if len(attempts)>=12: raise ValueError('12-source fetch budget exhausted')
    out={'attempt_id':len(attempts)+1,'url':url,'title':title,'stem':stem,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    reg=subprocess.run(['python',SCRIPT,'--ledger',str(ROOT/'ledger.json'),'add',url,'--title',title],capture_output=True,text=True)
    out['registration']=reg.stdout.strip()
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (academic research)'})
        try:
            response=urllib.request.urlopen(req,timeout=75)
        except urllib.error.HTTPError as e:
            response=e
        body=response.read()
        out.update(status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
        pdf=body.startswith(b'%PDF-')
        raw=ROOT/'sources'/(stem+('.pdf' if pdf else '.html'))
        raw.write_bytes(body);out['raw_path']=str(raw)
        txt=ROOT/'sources'/(stem+'.txt')
        if pdf:
            subprocess.run(['pdftotext','-layout',str(raw),str(txt)],check=True)
            text=txt.read_text()
            pages=text.split('\f')
            if not pages[-1].strip(): pages.pop()
            out['pdf_pages']=len(pages)
            (ROOT/'sources'/(stem+'.pages.json')).write_text(json.dumps(pages,indent=2))
            text='\n'.join(f'=== PDF page {i} ===\n'+p for i,p in enumerate(pages,1))
        else:
            parser=TextParser();parser.feed(body.decode('utf-8',errors='replace'))
            text='\n'.join(line.strip() for line in ''.join(parser.parts).splitlines() if line.strip())
            (ROOT/'sources'/(stem+'.links.json')).write_text(json.dumps(parser.links,indent=2))
        txt.write_text(text);out['text_path']=str(txt)
        numbered=ROOT/'sources'/(stem+'.lines.txt')
        numbered.write_text('\n'.join(f'{i:04d}|{line}' for i,line in enumerate(text.splitlines(),1)))
        out['line_path']=str(numbered)
        out['read_status']='retrieved_pending_read' if out['status']==200 else 'HTTP_error_body_not_source'
        print(json.dumps(out));print(text[:1600])
    except Exception as e:
        out['error']=str(e);out['read_status']='fetch_failed';print(json.dumps(out))
    attempts.append(out);log.write_text(json.dumps(attempts,indent=2))
    return out

if __name__=='__main__':
    fetch(*sys.argv[1:])
