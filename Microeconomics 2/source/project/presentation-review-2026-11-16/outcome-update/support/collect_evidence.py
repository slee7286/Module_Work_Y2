"""Bounded source refresh for replacement Siheon/Matteo slides."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import urllib.request
import json
from bs4 import BeautifulSoup
HERE=Path(__file__).resolve().parents[1]
HERE.mkdir(parents=True,exist_ok=True)
CAP=HERE/'captures'; CAP.mkdir(exist_ok=True)
LEDGER=HERE/'support/sources-ledger.json'
HELPER='/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
entries=[
('appeal','https://law.justia.com/cases/federal/appellate-courts/cadc/18-5214/18-5214-2019-02-26.html','D.C. Circuit decision, 26 February 2019'),
('annual2019','https://investors.att.com/~/media/Files/A/ATT-IR-V2/financial-reports/annual-reports/2019/complete-2019-annual-report.pdf','AT&T 2019 annual report'),
('annual2021','https://investors.att.com/~/media/Files/A/ATT-IR-V2/financial-reports/annual-reports/2021/complete-2021-annual-report.pdf','AT&T 2021 annual report'),
('hbo-launch','https://press.wbd.com/na/media-release/hbo-max/hbo-max-launches-today','HBO Max launches today, 27 May 2020'),
('retail-hike','https://variety.com/2019/digital/news/att-directv-now-price-hikes-plus-max-hbo-bundles-1203162278/','AT&T confirms DIRECTV Now price increases, March 2019'),
('separation','https://www.wbd.com/discovery-and-att-close-warnermedia-transaction','Discovery and AT&T close WarnerMedia transaction, April 2022'),
]
for key,url,title in entries:
    result=subprocess.check_output(['python3',HELPER,'--ledger',str(LEDGER),'add',url,'--title',title],text=True)
    print(key,result.strip())
def fetch(entry):
    key,url,title=entry
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=40) as r:
            data=r.read(); content_type=r.headers.get('Content-Type','')
        ext='pdf' if data.startswith(b'%PDF') else 'html'
        raw=CAP/(key+'.'+ext);raw.write_bytes(data)
        if ext=='pdf':
            text=subprocess.check_output(['pdftotext','-layout',str(raw),'-'],text=True)
            pages=text.split('\f');text='\n'.join(f'=== PHYSICAL PDF PAGE {i} ===\n'+p for i,p in enumerate(pages,1))
        else:
            soup=BeautifulSoup(data,'html.parser')
            for e in soup(['script','style','nav','footer','header']):e.decompose()
            main=soup.find('article') or soup.find('main') or soup
            text=main.get_text('\n',strip=True)
        (CAP/(key+'.txt')).write_text(text)
        return {'key':key,'url':url,'status':'retrieved','chars':len(text),'raw':str(raw)}
    except Exception as e:return {'key':key,'url':url,'status':'failed','error':str(e)}
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,entries))
(HERE/'support/fetch-register.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
