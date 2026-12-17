"""Reuse retained evidence, with a separate citation namespace for this guide."""
from pathlib import Path
import json,re,subprocess,sys
SUP=Path(__file__).resolve().parent;ROOT=SUP.parents[1]
HELPER=Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
LEDGER=SUP/'sources-ledger.json'
parent=json.loads((ROOT/'outcome-update/support/sources-ledger.json').read_text())
byid={s['id']:s for s in parent['sources']}
checks=ROOT.parent/'research-at-t-time-warner/08-primary-report-checks.md'
deck=json.loads((SUP/'siheon-slides.json').read_text())
rows=[
    ('chapter',byid[9]['url'],byid[9]['title'],ROOT/'outcome-update/captures/chapter.txt',['the government expert assumed a 50 percent split','Figure 2 plots the sum of Turner network rates','accounting for','HBO']),
    ('primary-checks',checks.as_uri(),'Retained original-report checks; bounded passage verification, not a new reread',checks,['That supports the distinction']),
    ('retail',byid[5]['url'],byid[5]['title'],ROOT/'outcome-update/captures/retail-hike.txt',['posted Wednesday, AT&T confirmed']),
    ('hbo',byid[8]['url'],byid[8]['title'],ROOT/'outcome-update/captures/hbo-launch-primary.txt',['HBO Max is available starting today priced at $14.99/month','Current HBO subscribers who get their service and are direct-billed through AT&T']),
    ('retrospective',byid[10]['url'],byid[10]['title'],ROOT/'outcome-update/captures/retrospective.txt',['The authors worked on behalf of AT&T','Turner network rates declined against the industry in 2020']),
    ('appeal',byid[7]['url'],byid[7]['title'],ROOT/'outcome-update/captures/appeal-official.txt',['at least during the seven-year period','after the long-term contracts expire']),
    ('slides',Path(deck['source']).as_uri(),'Your current compressed deck, visible slides 16–20; source of the on-slide wording',SUP/'siheon-slides.json',['$1,324 / $821 are customer lifetime values'])
]
def run(*args):
    return subprocess.check_output([sys.executable,str(HELPER),'--ledger',str(LEDGER),*map(str,args)],text=True)
def paragraph(text,needle):
    match=re.search(r'\s+'.join(re.escape(word) for word in needle.split()),text,re.I)
    if not match:raise ValueError('Missing retained passage: '+needle)
    lo=text.rfind('\n\n',0,match.start())+2;hi=text.find('\n\n',match.end())
    if hi<0:hi=len(text)
    if hi-lo>7000:lo=text.rfind('\n',0,match.start())+1;hi=text.find('\n',match.end())
    if hi<0:hi=len(text)
    return text[max(0,lo):hi].strip()
# Idempotent adds; do not reset or renumber an existing guide ledger.
for key,url,title,path,needles in rows:run('add',url,'--title',title)
ledger=json.loads(LEDGER.read_text());lookup={s['url']:s['id'] for s in ledger['sources']}
assert len({s['id'] for s in ledger['sources']})==len(ledger['sources'])
result={}
for key,url,title,path,needles in rows:
    identifier=lookup[url.rstrip('/')];text=path.read_text()
    for needle in needles:run('quote',identifier,'--text',paragraph(text,needle),'--from',path)
    result[key]={'id':identifier,'url':url,'title':title,'capture':str(path)}
(SUP/'citation-map.json').write_text(json.dumps(result,indent=2))
(SUP/'sources-generated.md').write_text(run('render','--style','markdown'))
print(json.dumps(result,indent=2))
