"""Audit leftover mathematical text separately from already-rendered expressions."""
from pathlib import Path
from collections import defaultdict
import json,re
from bs4 import BeautifulSoup,Comment
from latex_math import ROOT,SUP,skipped
inv=json.loads((SUP/'inventory.json').read_text());out=defaultdict(list);code={}
pattern=re.compile(r'[=<>≤≥∈∂∑Δαπγλδεκηβ]|\b(?:alpha|Delta|Lbar|pi_[a-z]|[pqwtGDS]_[a-zA-Z])\b|\d\s*[×−→]\s*\d')
for row in inv['pages']:
    soup=BeautifulSoup((ROOT/row['path']).read_text(),'html.parser')
    for node in soup.find_all(string=True):
        if isinstance(node,Comment) or skipped(node) or not str(node).strip():continue
        value=str(node).strip()
        if pattern.search(value):out[value].append({'page':row['path'],'tag':node.parent.name})
    for tag in soup.select('code'):
        if pattern.search(tag.get_text()):code[tag.get_text()]=row['path']
result={'leftover_code':code,'text':[{'source':v,'locations':locs} for v,locs in sorted(out.items())]}
(SUP/'remaining-expression-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps(result,indent=2,ensure_ascii=False))
