"""Build one portable, offline concept guide; never modify presentation inputs."""
from __future__ import annotations
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal
from hashlib import sha256
import base64,html,json,re,sys
from bs4 import BeautifulSoup

SUP=Path(__file__).resolve().parent
ROOT=SUP.parents[1]
sys.path.insert(0,str(ROOT/'latex-rendering/support'))
from latex_math import compile_tex,KATEX
OUTPUT=ROOT/'siheon-concepts.html'

CSS=r'''
:root{--paper:#fbfaf6;--ink:#1f302e;--muted:#52615b;--rule:#cbd5ce;--accent:#175c4e;--wash:#edf3ee}
*{box-sizing:border-box}html{scroll-padding-top:24px}body{margin:0;color:var(--ink);background:var(--paper);font:19px/1.75 "Optima","Candara","Liberation Sans",sans-serif;-webkit-font-smoothing:antialiased}a{color:var(--accent);text-underline-offset:4px}a:hover{text-decoration-thickness:2px}a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #b16c12;outline-offset:4px}
.intro,.layout{max-width:1240px;margin:0 auto;padding-left:48px;padding-right:48px}.intro{padding-top:68px;padding-bottom:42px}.eyebrow{font-size:14px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin:0 0 14px}h1,h2,h3,h4,blockquote{font-family:"Iowan Old Style",Georgia,"Liberation Serif",serif;font-weight:400}h1{font-size:clamp(36px,4.4vw,56px);line-height:1.12;letter-spacing:-.025em;max-width:1000px;margin:0 0 26px}h2{font-size:34px;line-height:1.22;margin:0 0 24px;letter-spacing:-.015em}h3{font-size:27px;line-height:1.3;margin:34px 0 16px}h4{font-size:25px;line-height:1.35;margin:0 0 18px}.lead{font-size:24px;line-height:1.5;max-width:820px;margin:0 0 18px}.scope,.qualification{font-size:16px;line-height:1.65;color:var(--muted)}.scope{max-width:820px;margin-bottom:0}.layout{display:grid;grid-template-columns:215px minmax(0,1fr);gap:56px;align-items:start}.contents{position:sticky;top:24px;border-top:1px solid var(--rule);padding-top:22px}.contents a{display:block;font-size:16px;line-height:1.5;text-decoration:none;padding:10px 0;color:var(--muted)}.contents a:hover{color:var(--accent);text-decoration:underline}.contents .eyebrow{margin-bottom:8px}main{min-width:0;max-width:820px}section{border-top:1px solid var(--rule);padding-top:28px;margin-bottom:64px;scroll-margin-top:26px}.opening h2{font-size:29px}.opening{padding-top:23px}p{margin:0 0 22px}strong{font-weight:700}ol,ul{padding-left:26px;margin:18px 0 26px}li{padding-left:5px;margin-bottom:12px}.chain{margin:26px 0 28px;padding-left:32px}.chain li{padding:0 0 11px 8px;margin:0}.chain li::marker{color:var(--accent);font-weight:700}blockquote{margin:32px 0 0;font-size:25px;line-height:1.5;color:var(--accent);padding:22px 0 0;border-top:1px solid var(--rule)}.definitions{margin:28px 0}.definitions dt{font-weight:700;margin:22px 0 7px}.definitions dd{margin:0 0 23px}.table-wrap{max-width:100%;margin:26px 0}table{border-collapse:collapse;width:100%;font-size:17px;line-height:1.6;text-align:left}th,td{padding:17px 15px;border-bottom:1px solid var(--rule);vertical-align:top}th:first-child,td:first-child{padding-left:0}th:last-child,td:last-child{padding-right:0}thead th{font-size:14px;color:var(--muted);font-weight:700}tbody th{font-weight:700;min-width:100px}td{width:42%}.muted{color:var(--muted);font-size:15px;font-weight:400}.qualification{margin-top:18px}.qualification strong{color:var(--ink)}details{border-top:1px solid var(--rule);margin:20px 0;padding:18px 0 4px}summary{cursor:pointer;font-weight:700;line-height:1.55;min-height:32px;list-style-position:outside;margin-left:20px;padding-left:5px}details[open] summary{margin-bottom:20px}details p{margin-left:0}details p:last-child{margin-bottom:16px}.deeper{margin:28px 0}.math-inline{display:inline-block;max-width:100%;vertical-align:-.13em;line-height:1.3}.math-inline .katex{font-size:1.04em}.math-display{display:block;overflow-x:auto;overflow-y:hidden;max-width:100%;min-width:0;background:var(--wash);padding:23px 20px;margin:26px 0;scrollbar-width:thin;line-height:1.4}.math-display .katex-display{margin:0;text-align:left}.math-display .katex-display>.katex{display:block;text-align:left;white-space:nowrap}.math-display .katex{font-size:1.12em}.worked-example{margin:28px 0;border-top:2px solid var(--accent);border-bottom:1px solid var(--rule)}.scenario-controls{display:flex;flex-wrap:wrap;gap:9px;padding:20px 0}button{appearance:none;cursor:pointer;font:600 15px/1.4 "Liberation Sans",sans-serif;color:var(--ink);background:var(--paper);border:1px solid #849c90;border-radius:3px;padding:11px 13px;min-height:44px}button.selected{background:var(--accent);border-color:var(--accent);color:white}button:hover{border-color:var(--ink)}.scenario{padding:9px 0 16px}.scenario[hidden]{display:none!important}.scenario .result{font-size:21px;color:var(--accent);font-weight:700}.scenario .math-display{margin:22px 0}.spoken{font-size:20px}.closing{padding:22px 0;border-top:1px solid var(--rule)}.handover{margin-top:26px}.sources{font-size:16px}.sources details{margin-top:0;border-top:0;padding-top:0}.sources summary{font-size:18px}.sources li{overflow-wrap:anywhere}footer{display:flex;justify-content:space-between;gap:18px;flex-wrap:wrap;border-top:1px solid var(--rule);padding:25px 0 44px;font-size:14px;color:var(--muted)}.visually-hidden{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0,0,0,0)!important;white-space:nowrap!important;border:0!important}
@media(max-width:1000px){.intro,.layout{padding-left:32px;padding-right:32px}.layout{grid-template-columns:180px minmax(0,1fr);gap:32px}h1{font-size:46px}h2{font-size:31px}}
@media(max-width:760px){body{font-size:18px;line-height:1.72}.intro,.layout{padding-left:23px;padding-right:23px}.intro{padding-top:36px;padding-bottom:30px}.layout{display:block}.intro h1{font-size:36px;line-height:1.15;letter-spacing:-.02em}.intro h1 br{display:none}.lead{font-size:21px}.contents{position:static;margin:0 0 36px;padding-top:16px}.contents a{font-size:16px;padding:9px 0;min-height:42px}.contents .eyebrow{margin-bottom:9px}h2{font-size:29px}h3{font-size:25px}.eyebrow{font-size:12px;letter-spacing:.08em}section{padding-top:24px;margin-bottom:48px}.math-display{padding:19px 12px;margin:23px 0}.math-display .katex{font-size:.98em}blockquote{font-size:23px}.scope,.qualification{font-size:15px}.definitions dt{line-height:1.55}.scenario-controls{gap:8px}button{font-size:14px;padding:10px 11px}.scenario h4{font-size:23px}.scenario .result{font-size:20px}.table-wrap table,.table-wrap tbody,.table-wrap tr,.table-wrap th,.table-wrap td{display:block;width:100%}.table-wrap thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}.table-wrap tr{padding:17px 0 21px;border-bottom:1px solid var(--rule)}.table-wrap th,.table-wrap td{border:0;padding:0!important}.table-wrap tbody th{font-size:20px;margin-bottom:14px}.table-wrap td{font-size:17px;margin-top:14px}.table-wrap td:before{content:attr(data-label);display:block;font-size:13px;color:var(--muted);font-weight:700;margin-bottom:5px}.spoken{font-size:18px}.sources{font-size:15px}summary{font-size:17px}footer{display:block}footer span{display:block;margin-top:12px}}
@media print{body{background:#fff;font-size:12pt;color:#111}.intro,.layout{max-width:none;padding:0}.intro{padding-bottom:20px}.intro h1{font-size:28pt}.layout{display:block}.contents,.scenario-controls,footer{display:none}main{max-width:none}section{margin-bottom:28px;padding-top:18px}h2{font-size:20pt;break-after:avoid}h3{font-size:17pt;break-after:avoid}.lead{font-size:15pt}blockquote{font-size:15pt}.math-display{background:none;padding:10px 0;overflow:visible}.table-wrap{overflow:visible}.worked-example{break-inside:avoid}.scope,.qualification{font-size:10pt}a{color:inherit}p{orphans:3;widows:3}}
'''
CSS+='\n.citation{font-size:.72em;font-style:normal;vertical-align:super;text-decoration:none;margin-left:2px;white-space:nowrap}.source-register{list-style:none;padding-left:0}.source-register li{padding-left:0;margin-bottom:15px}\n'
JS=r'''
(() => {
  document.querySelectorAll('a.citation').forEach(a=>a.addEventListener('click',()=>document.querySelector('#sources details').open=true));
  const buttons=[...document.querySelectorAll('[data-case]')];
  const panels=[...document.querySelectorAll('.scenario')];
  buttons.forEach(button=>button.addEventListener('click',()=>{
    buttons.forEach(b=>{const on=b===button;b.classList.toggle('selected',on);b.setAttribute('aria-pressed',String(on));});
    panels.forEach(panel=>panel.hidden=panel.id!=='case-'+button.dataset.case);
    const panel=document.getElementById('case-'+button.dataset.case);
    document.getElementById('case-announcement').textContent=panel.querySelector('h4').textContent+'. '+panel.querySelector('.result').textContent;
  }));
})();
'''

def decimal(value):
    return format((Decimal(value.numerator)/Decimal(value.denominator)).normalize(),'f')

def cases():
    rows=[]
    for key,title,a,m,L,d,explain in [
        ('baseline','Baseline: follow one subscriber group',F(1,2),F(12),F(8,100),F(1,4),'Every input here is invented and aligned to one month. Start with the customer count, then the contribution, then the bargaining increment.'),
        ('departures','Only departures change: 8% → 4%',F(1,2),F(12),F(4,100),F(1,4),'Half as many leave. DIRECTV gets half as many recaptured customers, so this fee increment halves. This is not a statement about the disputed 4.8% benchmark.'),
        ('diversion','Only DIRECTV diversion changes: 25% → 12.5%',F(1,2),F(12),F(8,100),F(1,8),'The same number leave the rival, but only half as many of those leavers choose DIRECTV. The remaining departures do not create DIRECTV recapture contribution.'),
        ('contribution','Only monthly contribution changes: $12 → $6',F(1,2),F(6),F(8,100),F(1,4),'The same customers arrive at DIRECTV, but each brings half as much comparable incremental contribution. The fee increment halves.'),
        ('weight','Only Turner’s bargaining weight changes: 0.50 → 0.70',F(7,10),F(12),F(8,100),F(1,4),'The recaptured customers and contribution do not change. The bargaining complement falls from 0.50 to 0.30, making the increment 60% of the baseline.')
    ]:
        N=F(1000);departures=N*L;recaptured=departures*d;contribution=recaptured*m
        increment=(1-a)*contribution;fee=increment/N
        assert fee==(1-a)*m*L*d
        rows.append(dict(key=key,title=title,a=decimal(a),m=decimal(m),L=decimal(L),d=decimal(d),departures=decimal(departures),recaptured=decimal(recaptured),contribution=decimal(contribution),increment=decimal(increment),fee=decimal(fee),explain=explain))
    assert [r['fee'] for r in rows]==['0.12','0.06','0.06','0.06','0.072']
    assert (1-F(7,10))/(1-F(1,2))==F(3,5)
    assert F(10)+F(1,2)*90==55 and F(10)+F(7,10)*90==73
    assert (F(120)/100-1)*100==20
    return rows

def panels(rows):
    out=[]
    for row in rows:
        q=row
        hidden=' hidden' if q['key']!='baseline' else ''
        tex=rf"\begin{{aligned}}\Delta w&=(1-{q['a']})\times{q['m']}\\&\quad\times{q['L']}\times{q['d']}\\&=\${q['fee']}.\end{{aligned}}"
        out.append(f'''<article class="scenario" id="case-{q['key']}" aria-labelledby="title-{q['key']}"{hidden}>
<h4 id="title-{q['key']}">{html.escape(q['title'])}</h4>
<p>{html.escape(q['explain'])}</p>
<p><strong>{q['departures']} leave</strong> → <strong>{q['recaptured']} choose DIRECTV</strong> → <strong>${q['contribution']} in recaptured contribution</strong> → <strong>${q['increment']} in this illustrative bargaining increment across the rival’s subscriber base.</strong></p>
\\[{tex}\\]
<p class="result">Fee increment: ${q['fee']} per rival subscriber for the month.</p>
<p class="qualification">Divide by all 1,000 rival subscribers—not only the departing or recaptured customers. This is not an observed fee or a household bill.</p>
</article>''')
    return ''.join(out)+'<p id="case-announcement" class="visually-hidden" aria-live="polite"></p>'

def embedded_css():
    raw=(KATEX/'dist/katex.min.css').read_text()
    count=0
    def replace_face(match):
        nonlocal count
        face=match.group(0)
        found=re.search(r'url\((fonts/[^)]+\.woff2)\)',face)
        if not found:raise ValueError('Font face without a local WOFF2 resource')
        data=base64.b64encode((KATEX/'dist'/found.group(1)).read_bytes()).decode('ascii')
        count+=1
        return re.sub(r'src:[^;}]+;?',f'src:url("data:font/woff2;base64,{data}") format("woff2");',face)
    result=re.sub(r'@font-face\{[^}]+\}',replace_face,raw)
    assert count>0
    assert not re.search(r'url\([\"\']?(?!data:)[a-zA-Z./]',result)
    return result,count

def main():
    evidence=json.loads((SUP/'siheon-slides.json').read_text())
    source=Path(evidence['source'])
    assert sha256(source.read_bytes()).hexdigest()==evidence['sha256'],'Deck changed after extraction; re-read it first'
    assert [row['physical'] for row in evidence['slides']]==[16,17,18,19,20]
    rows=cases()
    body=(SUP/'concepts-body.html').read_text().replace('WORKED_EXAMPLE_PANELS',panels(rows))
    tokens=[]
    delimiters=re.compile(r'\\\[(.*?)\\\]|\\\((.*?)\\\)',re.S)
    for match in delimiters.finditer(body):tokens.append((match.group(1) if match.group(1) is not None else match.group(2),match.group(1) is not None))
    compiled=compile_tex(tokens)
    def replace_math(match):
        tex=match.group(1) if match.group(1) is not None else match.group(2);display=match.group(1) is not None
        tag='div' if display else 'span';cls='math-display' if display else 'math-inline'
        return f'<{tag} class="{cls}" data-tex="{html.escape(tex,quote=True)}">{compiled[(tex,display)]}</{tag}>'
    body=delimiters.sub(replace_math,body)
    soup=BeautifulSoup(body,'html.parser')
    citation_map=json.loads((SUP/'citation-map.json').read_text())
    for cite in soup.select('cite[data-source]'):
        item=citation_map[cite['data-source']]
        cite.name='a';cite['class']='citation';cite['href']='#source-'+str(item['id'])
        cite['aria-label']='Source '+str(item['id']);cite['title']=item['title'];cite.string='['+str(item['id'])+']'
    source_markdown=(SUP/'sources-generated.md').read_text()
    register=soup.new_tag('ul',attrs={'class':'source-register'})
    for match in re.finditer(r'^\[(\d+)\] (\S+) — (.+)$',source_markdown,re.M):
        identifier,url,title=match.groups()
        li=soup.new_tag('li',id='source-'+identifier)
        li.append('['+identifier+'] ')
        link=soup.new_tag('a',href=url);link.string=title;li.append(link);register.append(li)
    assert len(register.select('li'))==len(citation_map)
    soup.select_one('#generated-source-list').replace_with(register)
    for table in soup.select('table'):
        table['role']='table'
        headers=[h.get_text(' ',strip=True) for h in table.select('thead th')]
        for tr in table.select('tr'):tr['role']='row'
        for th in table.select('thead th'):th['scope']='col';th['role']='columnheader'
        for tr in table.select('tbody tr'):
            for index,cell in enumerate(tr.find_all(['td','th'],recursive=False)):
                cell['role']='rowheader' if cell.name=='th' else 'cell'
                if cell.name=='th':cell['scope']='row'
                else:cell['data-label']=headers[index]
    for a in soup.select('a[href^="http"]'):a['target']='_blank';a['rel']='noopener noreferrer'
    katex_css,font_count=embedded_css()
    license_text=(KATEX/'LICENSE').read_text()
    output=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="A standalone teaching guide to Siheon's AT&T/Time Warner slides: recapture, bargaining weights, sensitivity and consumer evidence."><title>Siheon · Concepts behind the slides</title><style>{katex_css}\n{CSS}</style></head><body>{soup}<script>{JS}</script><!-- KaTeX license, retained with embedded assets:\n{license_text}\n--></body></html>'''
    OUTPUT.write_text(output,encoding='utf-8')
    projection=BeautifulSoup(str(soup),'html.parser')
    for excluded in projection.select('.sources,nav,footer,.katex'):excluded.decompose()
    prose='\n\n'.join(node.get_text(' ',strip=True) for node in projection.select('p,td,dd,dt'))
    (SUP/'citation-projection.md').write_text(prose+'\n\n'+source_markdown)
    receipt={'output':str(OUTPUT),'source':str(source),'physical_slides':[s['physical'] for s in evidence['slides']],'math_expressions':len(tokens),'embedded_woff2_fonts':font_count,'bytes':OUTPUT.stat().st_size,'worked_examples':rows,'source_unchanged':sha256(source.read_bytes()).hexdigest()==evidence['sha256']}
    (SUP/'build-receipt.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
