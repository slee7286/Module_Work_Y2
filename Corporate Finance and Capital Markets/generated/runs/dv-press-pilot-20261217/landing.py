"""Stage only the new pilot resources and an additive navigation change."""
from pathlib import Path
import json,hashlib,shutil,sys,re
root=Path(__file__).resolve().parent;old=root.parent/'contents-20261216'/'book02';dest=root/'delivery';g=root.parents[1]
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
prior=json.loads((old/'published.json').read_text()); prior_index=old/'index.html'
assert sha(g/'index.html')==sha(prior_index)==prior['index_sha256']
for name,h in prior['sha256'].items():assert sha(g/name)==h
stem='DV_Press_Section_13'
model=root/sys.argv[1];guide=root/sys.argv[2]/'publication'
checks=json.loads((model/'model-checks.json').read_text()); assert checks['sha256']==sha(model/(stem+'.xlsx'))
report=json.loads((guide/'build-report.json').read_text());assert report['status']=='checks-passed'
assert all(a['pages']==7 and a['anchor_pages']==[3,4,5,6,7,7] and sha(Path(a['pdf']))==a['sha256'] for a in report['artifacts'])
html=prior_index.read_text();assert html.count('</nav>')==html.count('</style>')==1
styles='''
aside{margin:1.25rem 0 0;border-left:4px solid #006965;padding:.8rem 1rem;background:#eff7f5;border-radius:0 .35rem .35rem 0;line-height:1.42}aside strong{display:block;margin-bottom:.2em}aside div{display:flex;flex-wrap:wrap;gap:.25em 1.25em;margin-top:.5em}aside a{padding:.2em 0;font-weight:550}aside a:last-child{font-weight:400}
'''
card='''
<aside aria-label="Section 13 practice"><strong>Section 13 · Valuing DV Press</strong>Would you pay $50 a share? Try 12 questions in Excel, then compare your reasoning with the worked guide.
<div><a href="DV_Press_Section_13.xlsx" download>Excel workbook</a><a href="DV_Press_Section_13.pdf">Worked guide</a><a href="DV_Press_Section_13_FULL.pdf">Guide with sources</a></div></aside>'''
updated=html.replace('</style>',styles+'</style>').replace('</nav>','</nav>'+card)
assert updated.replace(styles,'').replace(card,'')==html
assert len(re.findall(r'<a href="',updated))==prior['links']+3
files=[model/(stem+'.xlsx'),guide/(stem+'.pdf'),guide/(stem+'_FULL.pdf')]
assert all(not (g/p.name).exists() for p in files)
dest.mkdir()
for p in files:shutil.copyfile(p,dest/p.name)
(dest/'index.html').write_text(updated)
(root/'staged.json').write_text(json.dumps({q.name:sha(q) for q in dest.iterdir()},indent=2))
print('Pilot ready for browser review:',[q.name for q in dest.iterdir()])
