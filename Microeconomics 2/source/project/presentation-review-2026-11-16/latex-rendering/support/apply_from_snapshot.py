"""Render from immutable HTML snapshots, stage all pages, then commit only conserved outputs."""
from pathlib import Path
from urllib.parse import quote
from copy import deepcopy
import json,os,sys
from bs4 import BeautifulSoup
from latex_math import ROOT,SUP,assets,registry,compile_tex,REFLOWS,PANELS,render_html,logical_text
sys.path.insert(0,str(ROOT/'math-expansion/support'))
from deck_path import resolve_preview_deck
inv=json.loads((SUP/'inventory.json').read_text());rules=registry();assets()
compile_tex([(r['latex'],bool(r.get('display'))) for r in rules.values()]+[(t,True) for t in REFLOWS.values()]+[(t,True) for group in PANELS.values() for t in group])
manifest=json.loads((ROOT/'math-expansion/support/build-manifest.json').read_text())
deck=resolve_preview_deck(manifest,ROOT.parent)
bad=deepcopy(manifest);bad['manifest'][0]['visible']=not bad['manifest'][0]['visible']
try:resolve_preview_deck(bad,ROOT.parent)
except ValueError:pass
else:raise AssertionError('Deck fallback must reject mismatched visibility')
stage=SUP/'staged-html';details=[];staged=[]
for row in inv['pages']:
    page=ROOT/row['path'];snapshot=SUP/'before-html'/row['path'];original=snapshot.read_text()
    if logical_text(BeautifulSoup(page.read_text(),'html.parser'))!=logical_text(BeautifulSoup(original,'html.parser')):
        raise AssertionError('Reader content changed since snapshot: '+row['path'])
    output,result=render_html(original,page)
    if row['path']=='math-expansion/index.html':
        soup=BeautifulSoup(output,'html.parser')
        anchors=[a for a in soup.select('a[href]') if a.get_text()=='Editable PowerPoint']
        assert len(anchors)==1
        anchors[0]['href']=quote(os.path.relpath(deck,page.parent),safe='/')
        output=str(soup);result['download_target']=str(deck)
    target=stage/row['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_text(output)
    details.append(result);staged.append((target,page))
# No live page is replaced until all mathematical compilation and source checks pass.
for target,page in staged:os.replace(target,page)
report={'pages':len(details),'math_expressions':sum(r['existing_or_new_math'] for r in details),'new_conversions':sum(r['converted'] for r in details),'panels':sum(r['added_equation_panels'] for r in details),'details':details,'offline':True,'engine':'Strict local KaTeX HTML+MathML; original expressions retained; mobile equation reflow','download_target':str(deck)}
(SUP/'conversion-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in report.items() if k!='details'},indent=2))
