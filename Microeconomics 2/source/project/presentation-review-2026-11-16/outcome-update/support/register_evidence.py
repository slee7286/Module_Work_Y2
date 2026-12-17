"""Register retained sources and attach exact source excerpts before drafting."""
from pathlib import Path
import json,subprocess,shutil,urllib.request
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent.parent
LEDGER=HERE/'support/sources-ledger.json'
HELPER='/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
def run(*args):
    return subprocess.check_output(['python3',HELPER,'--ledger',str(LEDGER),*map(str,args)],text=True)
retained=[('appeal-official','https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf','D.C. Circuit official opinion; retained primary capture, 26 February 2019',ROOT/'research-at-t-time-warner/captures/appeal.txt'),('hbo-launch-primary','https://press.wbd.com/us/media-release/hbo-max-launches-today','HBO Max launch, retained public press release captured 8 November 2026',ROOT/'research-at-t-time-warner/aftermath-20261108/captures/hbo-max-launch-2020.txt'),('chapter',(ROOT/'Micro 2 Group Project - Chapter 5.md').as_uri(),'Assigned Chapter 5, Carlton et al.; defence authors',ROOT/'Micro 2 Group Project - Chapter 5.md'),('retrospective','https://web.archive.org/web/20240723174700id_/https://chicagounbound.uchicago.edu/cgi/viewcontent.cgi?article=2753&context=jle','Carlton et al. 2022 retrospective, published text as archived 23 July 2024',ROOT/'research-at-t-time-warner/aftermath-20261108/later-studies/sources/carlton-2022-archived.txt')]
for key,url,title,path in retained:
    print(run('add',url,'--title',title).strip());shutil.copy2(path,HERE/'captures'/(key+'.txt'))
ledger=json.loads(LEDGER.read_text());byurl={s['url']:s for s in ledger['sources']}
print('SOURCES',[(s['id'],s['title']) for s in ledger['sources']])
# Exact sentence/paragraph selection is literal from retrieved bodies, not retyped paraphrase.
selectors={
'annual2019':['$700 million in synergies'],
'annual2021':['Programming                                       15,286','Operating Income                                    7,239'],
'retail-hike':['posted Wednesday, AT&T confirmed that the prices of all DirecTV Now base packages will increase by $10 per month effective April 12, 2019.'],
'separation':['announced that they have closed their transaction to combine the WarnerMedia business with Discovery.'],
'appeal-official':['accepted the Nash bargaining theory as an economic principle','The $352 million, therefore, was not cost savings to consumers','at least during the seven-year period'],
'hbo-launch-primary':['HBO Max is available starting today priced at $14.99/month from WarnerMedia.','Current HBO subscribers who get their service and are direct-billed through AT&T'],
'chapter':['Figure 2 plots the sum of Turner network rates','the government expert assumed a 50 percent split','For margins, the financial data'],
'retrospective':['Carlton served as the main economic expert for AT&T','Turner network rates declined against the industry in 2020'],
}
keyids={'annual2019':2,'annual2021':3,'retail-hike':5,'separation':6,'appeal-official':7,'hbo-launch-primary':8,'chapter':9,'retrospective':10}
extracts=[]
for key,needles in selectors.items():
    path=HERE/'captures'/(key+'.txt');text=path.read_text()
    for needle in needles:
        # Whitespace may differ in PDF; locate in normalized text, then quote exact original paragraph.
        if needle in text:pos=text.index(needle)
        else:
            import re
            m=re.search(r'\s+'.join(re.escape(x) for x in needle.split()),text)
            if not m:raise ValueError('Missing '+key+': '+needle)
            pos=m.start()
        lo=max(text.rfind('\n\n',0,pos)+2,0);hi=text.find('\n\n',pos)
        if hi<0:hi=len(text)
        if hi-lo>6500:lo=max(text.rfind('\n',0,pos)+1,0);hi=text.find('\n',pos)
        quote=text[lo:hi].strip()
        print(run('quote',keyids[key],'--text',quote,'--from',path).strip())
        extracts.append({'source':keyids[key],'capture':str(path),'needle':needle,'exact_quote':quote,'line_start':text[:lo].count('\n')+1})
(HERE/'support/exact-evidence.json').write_text(json.dumps(extracts,indent=2,ensure_ascii=False))
print(json.dumps({'sources':len(ledger['sources']),'quote_entries':len(extracts),'scope':'Two live URLs blocked; legal opinion and HBO press release reused with retained capture provenance. No full-source reread claimed.'},indent=2))
