"""Offline HTML reading edition with full-text master, local math, diagrams and search."""
from pathlib import Path
from html import escape
import json
import re
import shutil
import subprocess
from urllib.parse import unquote, quote, urlsplit
import markdown
from bs4 import BeautifulSoup

PACK=Path(__file__).resolve().parents[1]
SUPPORT=PACK/'support'
ASSETS=PACK/'assets'
CHAPTERS=[('EDITING-BRIEF','Editing brief','What changed and what must stay consistent'),('OUTCOME-AND-CONCLUSIONS','Outcome and conclusions','Court result, evidence, conditional judgment'),('SLIDE-RECONSTRUCTION','Slide reconstruction','Every slide, actual text, images and proposed speech'),('MODEL-AND-VISUAL-SPEC','Models and visuals','Games, matrices, assumptions and editable diagrams'),('THEORY-EXPLAINED','Economic theory','Complete explanations and derivations'),('LECTURE-CONNECTIONS','Lecture connections','Verified notes and case-extension boundaries'),('EVIDENCE-AND-VERIFICATION','Evidence and verification','Source routes, checks and limits'),('SPEAKER-SCRIPTS','Speaker scripts','The same scripts as the delivered deck notes'),('RECONCILIATION','Reconciliation record','Destination of every original Main slide')]
for stem,_,_ in CHAPTERS:
    if not (PACK/(stem+'.md')).exists():raise FileNotFoundError(stem+'.md is not ready')
SPEC=json.loads((SUPPORT/'main-blueprint.json').read_text())

def write(name,text):
    (PACK/name).write_text(text,encoding='utf-8')

# SVGs deliberately preserve both optimal continuations and the selected path.
regimes=[('pre-merger','M04: before integration',(0,0),'AA','Low'),('unprotected','M05: integrated, unprotected',(20,0),'RA','High'),('lower-recapture','M09: weaker recapture',(5,0),'AA','Low'),('arbitration','M12: assumed arbitration',(10,90),'AA','Low')]
for key,title,fallback,plan,chosen in regimes:
    elems=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 530" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">Rival offers Low or High; Turner observes and accepts or rejects. Turner-first payoffs. Selected {chosen}, {plan}. Arbitration ties require selection.</desc><rect width="1080" height="530" fill="#fff"/><style>text{{font-family:Arial,sans-serif;fill:#172d3a}} .pay{{font-size:26px;font-weight:bold}} .label{{font-size:21px}} .note{{font-size:18px}}</style>',f'<text x="40" y="40" class="pay">{escape(title)}</text>']
    coords=[(140,270),(370,270),(710,270),(940,270)]
    # nodes: root 540,100; responders 255,210 and 825,210, leaves y365.
    for idx,(rx,label,offer) in enumerate([(255,'Low',(10,90)),(825,'High',(30,70))]):
        selected=chosen==label
        elems.append(f'<path d="M540 110 L{rx} 205" stroke="'+('#11796e' if selected else '#b7c7ce')+f'" stroke-width="{5 if selected else 2}" fill="none"/><text x="{(540+rx)//2}" y="145" class="label">{label}</text>')
        for a,(x,_) in enumerate(coords[idx*2:idx*2+2]):
            action='A' if a==0 else 'R';optimal=action==plan[idx]
            colour='#11796e' if optimal else '#b7c7ce'
            elems.append(f'<path d="M{rx} 225 L{x} 350" stroke="{colour}" stroke-width="{4 if optimal else 2}" fill="none"/><text x="{(rx+x)//2-20}" y="295" class="label">{"Accept" if a==0 else "Reject"}</text>')
            value=offer if a==0 else fallback
            elems.append(f'<rect x="{x-77}" y="350" width="154" height="68" rx="10" fill="{"#e5f3ee" if selected and optimal else "#f2f5f7"}" stroke="{colour}"/><text x="{x}" y="392" text-anchor="middle" class="pay">({value[0]}, {value[1]})</text>')
        elems.append(f'<circle cx="{rx}" cy="215" r="11" fill="#17394c"/><text x="{rx}" y="190" text-anchor="middle" class="label">Turner-side owner</text>')
    elems+=['<circle cx="540" cy="110" r="11" fill="#17394c"/><text x="540" y="85" text-anchor="middle" class="label">Rival offers</text>','<text x="40" y="464" class="note">Invented profit points; order = Turner-side owner, rival. Teal = optimal reply / selected offer.</text>']
    elems.append('<text x="40" y="498" class="note">'+('Low is a tie: accept-on-tie selects AA. Low,RA is another SPE with the same payoffs.' if key=='arbitration' else f'Selected SPE: {chosen},{plan}. Blackout continuation need not be reached.')+'</text></svg>')
    svg=''.join(elems).replace('text{font-family:Arial,sans-serif;fill:#172d3a}', 'text{font-family:Arial,sans-serif;fill:#172d3a;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}')
    (ASSETS/f'tree-{key}.svg').write_text(svg)
model=PACK/'MODEL-AND-VISUAL-SPEC.md'
# Generated HTML embeds the matching SVGs without changing the authored Markdown.

readme='''# AT&T / Time Warner — current Main-based handoff

Latest revision: [new Siheon and Matteo slides, sources and scripts](../outcome-update/index.html). That update replaces the visible ending of the deck in this baseline guide. The earlier reconstruction and scripts below remain the pre-update reference; use the update for current physical slides 14–20.

## Open the reading guide

[Open the HTML reading guide](index.html). It opens directly from disk: no server, login, network or build step is needed. Search all chapters, jump through a chapter's contents, open slide images, or use the combined full-text master. Equations, fonts and diagrams are local; there is no CDN dependency.

[Read the complete combined master](MASTER-HANDOFF.md) · [HTML master](master-handoff.html)

This is the reconciled edition for `A6 Comprehensive Development Deck - Main - Reconciled.pptx`, based on the actual Main package. 20 visible slides, 39 hidden backups, 59 total. All 55 original Main slides were retained. Main script budgets sum to 13:55; 20 seconds of handovers give 14:15, leaving 45 seconds. Those are planning budgets, not a measured no-notes rehearsal.

## Chapters

'''
for stem,label,desc in CHAPTERS:readme+=f'- [{label}]({stem}.md): {desc}. [HTML]({stem.lower()}.html).\n'
readme+='''
## Presentation and supporting files

- [Editable presentation](../../Group%20Work/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pptx)
- [Actual main-show PDF](../reconciliation-main/render/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pdf)
- [Current Main blueprint](support/main-blueprint.json)
- [Exact read-back of all 59 slides](support/deck-readback.json)
- [Current finite-game calculations](support/model-checks.json)
- [Document and HTML verification receipt](support/site-verification.json)
- [Prior deck verification receipt](support/deck-verification.json)
- [Lecture locator verification receipt](support/lecture-verification.json)

The theory, lecture connections, numerical contract, outcome analysis and slide mapping in this folder supersede the earlier complete-pack proposal. That earlier pack and earlier decks remain archived outside this folder; they are not alternative current instructions. No source deck or research input is modified by this documentation build.

## What remains for the group

Approve the proposed speech and conditional stance; rehearse without notes; test the actual presentation machine. Court clearance, an observed affiliate-revenue path and consumer welfare remain distinct. Complete operative arbitration terms, confidential-input replication and a causal consumer-welfare retrospective remain genuine evidence gaps.
'''
write('README.md',readme)

# Assemble the Markdown master in full. Namespaced reference definitions avoid collisions.
master=['# Complete Main-based handoff\n\nCurrent edition for the delivered Main-based deck. All substantive chapters follow in full. See [the HTML guide](index.html) for sidebar navigation and search.\n\n']
for n,(stem,label,_) in enumerate(CHAPTERS):
    text=(PACK/(stem+'.md')).read_text()
    defs=re.findall(r'^\[([^\]]+)\]:',text,re.M)
    for name in defs:
        new=f'c{n}-{name}'
        text=re.sub(r'(?m)^\['+re.escape(name)+r'\]:',f'[{new}]:',text)
        text=text.replace(']['+name+']',']['+new+']')
    text=re.sub(r'(?m)^(#{1,5}) ',r'\1# ',text)
    master.append(f'\n\n---\n\n<a id="chapter-{stem.lower()}"></a>\n\n'+text)
write('MASTER-HANDOFF.md',''.join(master))

CSS='''@font-face{font-family:ReaderSerif;src:local("Liberation Serif")} :root{--ink:#20333e;--muted:#5f737c;--paper:#fcfbf7;--line:#d8e0df;--teal:#116d63;--rail:#f0f3ee}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:30px}body{margin:0;background:var(--paper);color:var(--ink);font-family:system-ui,sans-serif;line-height:1.75;font-size:18px}a{color:var(--teal);text-underline-offset:4px;overflow-wrap:anywhere}a:hover{text-decoration-thickness:2px}button,input{font:inherit}button{cursor:pointer;border:1px solid var(--line);border-radius:7px;background:white;padding:7px 13px;color:var(--ink)}.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:10px;z-index:20;background:white}.rail{position:fixed;inset:0 auto 0 0;width:280px;padding:32px 25px;overflow:auto;background:var(--rail);border-right:1px solid var(--line)}.brand{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}.rail .case{font:29px/1.2 Georgia,serif;margin:12px 0 24px}.rail nav a{display:block;text-decoration:none;padding:8px 10px;margin:3px 0;font-size:15px;border-radius:5px}.rail nav a[aria-current=page]{background:white;border-left:3px solid var(--teal);font-weight:650}.rail input{width:100%;padding:10px;border:1px solid #b5c9c2;border-radius:6px;background:white;font-size:15px}.rail label{font-size:13px;color:var(--muted)}main{margin-left:280px;padding:48px 60px 100px;max-width:1240px}.kicker{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--teal);font-weight:700}.toolbar{display:flex;gap:18px;flex-wrap:wrap;align-items:center;font-size:14px;margin-bottom:28px}.toolbar a{color:var(--muted)}h1,h2,h3{font-family:Georgia,ReaderSerif,serif;font-weight:normal;line-height:1.22;letter-spacing:-.02em}h1{font-size:49px;max-width:860px;margin:15px 0 30px}h2{font-size:32px;margin:58px 0 20px;border-top:1px solid var(--line);padding-top:27px}h3{font-size:25px;margin-top:32px}h4{font-size:19px;margin-top:28px}p,li{max-width:85ch}blockquote{border-left:3px solid #87b2a6;margin:26px 0;padding:4px 23px;color:#39595a;background:#f0f5ef}blockquote p{margin:9px 0}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.55;margin:22px 0}th,td{padding:12px 14px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}th{background:#edf2ec;font-weight:650}tbody tr:nth-child(even){background:#f7f7f2}.table-scroll{overflow-x:auto;width:100%}img{max-width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:7px;margin:24px 0}code{font-size:.86em;white-space:break-spaces;overflow-wrap:anywhere;background:#eef1ed;padding:2px 4px;border-radius:3px}pre{overflow:auto;padding:20px;background:#eef1ed}pre code{white-space:pre;overflow-wrap:normal}details{padding:14px 18px;border:1px solid var(--line);border-radius:7px;margin:20px 0}summary{cursor:pointer;color:var(--teal)}.toc{font-size:15px;background:#f4f5ef;border:1px solid var(--line);padding:20px 25px;margin:25px 0}.toc ul{margin:5px 0}.math-display{overflow:auto;padding:14px 4px}.katex-display{margin:.5em 0!important}.katex{font-size:1.13em!important}.chapter{margin:80px 0}.search-results{background:white;border:1px solid var(--line);padding:24px;margin:24px 0}.result{padding:15px 0;border-bottom:1px solid var(--line)}.result p{font-size:15px;color:var(--muted);margin:6px 0}.intro{font:23px/1.6 Georgia,serif;color:#49636b;max-width:65ch}.route-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 35px}.route{padding:24px 0;border-top:1px solid var(--line)}.route small{display:block;color:var(--muted);font-size:14px}.route a{font:25px/1.3 Georgia,serif;text-decoration:none}.metrics{display:flex;gap:35px;flex-wrap:wrap;border-block:1px solid var(--line);padding:22px 0;margin:32px 0}.metrics strong{display:block;font:32px Georgia,serif}.metrics span{font-size:13px;color:var(--muted)}.footer{border-top:1px solid var(--line);margin-top:65px;padding-top:20px;color:var(--muted);font-size:14px}.mobile-menu{display:none}.diagram-gallery{margin:30px 0}.diagram-gallery img{background:white} [hidden]{display:none!important}@media(max-width:1000px){main{padding:38px 30px;margin-left:245px}.rail{width:245px;padding:28px 18px}h1{font-size:39px}}@media(max-width:720px){body{font-size:17px}.rail{position:relative;width:auto;border-right:0;border-bottom:1px solid var(--line);padding:18px 22px}.rail .case{font-size:24px;margin:7px 0 14px}.rail nav{display:none}.rail.open nav{display:block}.mobile-menu{display:inline-block;position:absolute;right:22px;top:23px}main{margin:0;padding:26px 22px 65px}h1{font-size:35px}h2{font-size:28px}.route-grid{grid-template-columns:1fr}.metrics{gap:23px}th,td{min-width:135px;padding:9px} .toolbar{gap:12px}.katex{font-size:1em!important}}@media print{.rail,.toolbar,.search-results,.toc,.footer{display:none!important}main{margin:0;padding:0;max-width:none}body{font-size:11pt;color:black;background:white}h1{font-size:28pt}h2{break-after:avoid;font-size:21pt}h3{break-after:avoid;font-size:16pt}img,table{break-inside:avoid}a{color:inherit;text-decoration:none}.chapter{break-before:page}details{display:block}details>*{display:block!important}.table-scroll{overflow:visible}}'''
(ASSETS/'reader.css').write_text(CSS+'\narticle,section,main{min-width:0;overflow-wrap:anywhere}.math-display{max-width:100%;width:100%;overflow-x:auto}.katex-display>.katex{white-space:nowrap}.table-scroll{max-width:100%}\n')
DIST=SUPPORT/'webdeps/node_modules/katex/dist'
shutil.copy2(DIST/'katex.min.css',ASSETS/'katex.min.css')
shutil.copytree(DIST/'fonts',ASSETS/'fonts',dirs_exist_ok=True)
# Batch prerender TeX to HTML+MathML, with no runtime script or network dependency.
formulas=[]
texts={stem:(PACK/(stem+'.md')).read_text() for stem,_,_ in CHAPTERS}
for text in texts.values():
    formulas+=re.findall(r'\\\[(.*?)\\\]',text,re.S)
    formulas+=re.findall(r'\\\((.*?)\\\)',text,re.S)
formulas=list(dict.fromkeys(formulas))
(SUPPORT/'math-input.json').write_text(json.dumps(formulas))
node="const fs=require('fs');const k=require(process.argv[1]);let a=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));process.stdout.write(JSON.stringify(a.map(t=>k.renderToString(t,{displayMode:true,throwOnError:true,output:'htmlAndMathml'}))));"
rendered=json.loads(subprocess.check_output(['node','-e',node,str(SUPPORT/'webdeps/node_modules/katex'),str(SUPPORT/'math-input.json')],text=True))
MATH=dict(zip(formulas,rendered))
(SUPPORT/'math-render.json').write_text(json.dumps({'formulas':len(formulas),'all_rendered':True}))

def convert(text,stem):
    protected=[]
    def protect(m):
        protected.append('<div class="math-display">'+MATH[m.group(1)]+'</div>')
        return f'\n\nMATHPLACEHOLDER{len(protected)-1}END\n\n'
    text=re.sub(r'\\\[(.*?)\\\]',protect,text,flags=re.S)
    text=re.sub(r'\\\((.*?)\\\)',protect,text,flags=re.S)
    md=markdown.Markdown(extensions=['tables','fenced_code','toc','sane_lists'],extension_configs={'toc':{'permalink':False,'toc_depth':'2-3'}})
    html=md.convert(text)
    for i,value in enumerate(protected):html=html.replace(f'<p>MATHPLACEHOLDER{i}END</p>',value)
    soup=BeautifulSoup(html,'html.parser')
    for t in list(soup.find_all('table')):
        wrapper=soup.new_tag('div',attrs={'class':'table-scroll','tabindex':'0'});t.wrap(wrapper)
    for img in soup.find_all('img'):
        img['loading']='lazy';img['decoding']='async'
    for a in soup.find_all('a',href=True):
        u=urlsplit(a['href']);name=Path(unquote(u.path)).name
        if u.scheme in ('http','https'):
            a['rel']='noopener noreferrer'
        if not u.scheme and name.endswith('.md') and (PACK/unquote(u.path)).resolve().parent==PACK:
            a['href']=name[:-3].lower()+'.html'+('#'+u.fragment if u.fragment else '')
    if stem=='MODEL-AND-VISUAL-SPEC':
        h=soup.find('h2',id='2-one-sequential-offer-game-four-continuations')
        gallery=soup.new_tag('div',attrs={'class':'diagram-gallery'})
        for key,title,_,_,_ in regimes:
            im=soup.new_tag('img',src=f'assets/tree-{key}.svg',alt=title,loading='lazy');gallery.append(im)
        if h:h.insert_before(gallery)
    return str(soup),md.toc

NAV=[('index','Reading guide')]+[(s.lower(),label) for s,label,_ in CHAPTERS]+[('master-handoff','Complete master')]

def shell(stem,title,body,toc='',source=None):
    body='<aside style="padding:18px;border:1px solid #b5c9c2;background:#e5f3ee"><strong>Latest presentation: Math Expanded.</strong> <a href="../math-expansion/index.html">Open the current 25-slide show, PDF, worked equations and notes.</a> This page retains the complete 59-slide baseline theory/lecture guide; its old slide positions are historical. The current deck has 69 slides: 25 visible and 44 hidden. <a href="../outcome-update/index.html">Outcome evidence</a> is retained separately.</aside>'+body
    nav=''.join(f'<a href="{slug}.html"'+(' aria-current="page"' if slug==stem else '')+f'>{escape(label)}</a>' for slug,label in NAV)
    tools='<a href="index.html">Reading guide</a>'+(f'<a href="{source}">Markdown original</a>' if source else '')+'<button id="print" type="button">Print / save PDF</button>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} — AT&amp;T / Time Warner</title><link rel="stylesheet" href="assets/reader.css"><link rel="stylesheet" href="assets/katex.min.css"></head><body><a href="#content" class="skip">Skip to content</a><aside class="rail"><div class="brand">Microeconomics 2 · A6</div><div class="case">AT&amp;T /<br>Time Warner</div><button class="mobile-menu" aria-expanded="false" aria-controls="chapters">Chapters</button><label for="search">Search every chapter</label><input id="search" type="search" placeholder="Try: arbitration, M17…" autocomplete="off"><nav id="chapters" aria-label="Chapters">{nav}</nav></aside><main id="content"><div class="toolbar">{tools}</div><div class="kicker">Reconciled Main edition</div><section id="results" class="search-results" aria-live="polite" hidden></section>{('<details class="toc"><summary>On this page</summary>'+toc+'</details>') if toc else ''}<article>{body}</article><footer class="footer">Baseline Main-based handoff · 20 visible / 39 hidden slides · Planned 14:15, not measured rehearsal.<br>Source decks and research remain unchanged. Legal clearance is not a consumer-welfare estimate.</footer></main><script src="assets/search-data.js"></script><script src="assets/reader.js"></script></body></html>'''

JS='''(()=>{const input=document.querySelector('#search'),out=document.querySelector('#results');function search(){const q=input.value.trim().toLowerCase();out.hidden=!q;if(!q){out.replaceChildren();return}const terms=q.split(/\\s+/),matches=window.READING_INDEX.filter(x=>terms.every(t=>(x.title+' '+x.text).toLowerCase().includes(t))).slice(0,30);out.replaceChildren();const h=document.createElement('h2');h.textContent=matches.length?`Search results (${matches.length})`:'No matching sections';out.append(h);for(const x of matches){const d=document.createElement('div');d.className='result';const a=document.createElement('a');a.href=x.url;a.textContent=x.title;const p=document.createElement('p');const pos=x.text.toLowerCase().indexOf(terms[0]);p.textContent=(pos>65?'…':'')+x.text.slice(Math.max(0,pos-65),Math.max(0,pos-65)+230)+'…';d.append(a,p);out.append(d)}}input.addEventListener('input',search);input.addEventListener('keydown',e=>{if(e.key==='Escape'){input.value='';search()}});document.querySelector('#print').addEventListener('click',()=>{document.querySelectorAll('details').forEach(x=>x.open=true);window.print()});const menu=document.querySelector('.mobile-menu');menu.addEventListener('click',()=>{const open=document.querySelector('.rail').classList.toggle('open');menu.setAttribute('aria-expanded',String(open))});document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key==='k'){e.preventDefault();input.focus()}})})();'''
(ASSETS/'reader.js').write_text(JS)
search=[];master_html=[];master_toc=[]
for stem,label,_ in CHAPTERS:
    body,toc=convert(texts[stem],stem)
    write(stem.lower()+'.html',shell(stem.lower(),label,body,toc,stem+'.md'))
    soup=BeautifulSoup(body,'html.parser')
    for heading in soup.find_all(['h1','h2','h3']):
        if not heading.get('id'):continue
        words=[]
        for sib in heading.next_siblings:
            if getattr(sib,'name',None) in ['h1','h2','h3']:break
            words.append(sib.get_text(' ',strip=True) if hasattr(sib,'get_text') else str(sib))
        search.append({'title':label+' · '+heading.get_text(' ',strip=True),'url':stem.lower()+'.html#'+heading['id'],'text':' '.join(words)})
    # Prefix IDs and same-chapter links for a collision-free full master.
    for elem in soup.find_all(id=True):elem['id']=stem.lower()+'--'+elem['id']
    for a in soup.find_all('a',href=True):
        if a['href'].startswith('#'):a['href']='#'+stem.lower()+'--'+a['href'][1:]
    master_html.append(f'<section class="chapter" id="chapter-{stem.lower()}">'+str(soup)+'</section>')
    master_toc.append(f'<li><a href="#chapter-{stem.lower()}">{escape(label)}</a></li>')
write('master-handoff.html',shell('master-handoff','Complete master','<h1>Complete Main-based handoff</h1><p class="intro">Every substantive chapter in one reading edition. Use the chapter links or search; the text is included in full.</p>'+''.join(master_html),'<ul>'+''.join(master_toc)+'</ul>','MASTER-HANDOFF.md'))
(ASSETS/'search-data.js').write_text('window.READING_INDEX='+json.dumps(search,ensure_ascii=False).replace('</','<\\/')+';')
index='''<h1>One deck.<br>One coherent reading guide.</h1><p class="intro">The economic argument, the actual slides and the lecture connections—reconciled to the Main-based presentation, in a single place.</p><div class="metrics"><div><strong>20 + 39</strong><span>visible slides + hidden development</span></div><div><strong>14:15</strong><span>planned talk including handovers</span></div><div><strong>55 / 55</strong><span>original Main slides retained</span></div></div><h2>Start with the question you need to answer</h2><div class="route-grid">'''
for stem,label,desc in CHAPTERS:index+=f'<div class="route"><a href="{stem.lower()}.html">{escape(label)}</a><small>{escape(desc)}</small></div>'
index+='''<div class="route"><a href="master-handoff.html">Read everything together</a><small>All chapters in full, with a combined contents list</small></div></div><h2>The position, in one paragraph</h2><p>Usable arbitration with continued carriage strengthens the case for allowing this particular merger because it changes the disagreement option behind the alleged harm. The size of the predicted effect depended on disputed inputs. Neither the court victory nor the early Turner revenue chart proves harmlessness or a consumer benefit. The argument remains conditional on usable protection, a meaningful benchmark, relevant coverage and duration, real efficiencies and consumer pass-through.</p><h2>Presentation and editable originals</h2><p><a href="../../Group%20Work/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pptx">Open the editable PowerPoint</a> · <a href="../reconciliation-main/render/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pdf">Open the actual main-show PDF</a> · <a href="README.md">Markdown index</a></p><p>This guide works directly from disk, including search, diagrams and equations. No server or network is required. Print any chapter or the combined master to save a reading PDF. Original research links remain local to the project tree; moving this folder alone will not carry those source files with it.</p><h2>What still needs human verification</h2><p>The scripts and 14:15 budget are proposed, not a measured rehearsal or team approval. Test the actual presentation machine and rehearse without notes. Full operative arbitration terms, confidential-model replication and an identified consumer-welfare effect remain evidence gaps. Earlier proposal packs are archived; this folder is the current companion edition.</p>'''
write('index.html',shell('index','Reading guide',index,source='README.md'))
import sys
sys.path.insert(0,str(PACK.parent/'latex-rendering/support'))
from latex_math import render_folder as render_latex_math
render_latex_math(PACK)
print(json.dumps({'html_pages':len(CHAPTERS)+2,'chapters':len(CHAPTERS),'search_sections':len(search),'math_formulas':len(formulas),'full_master':True,'offline':True},indent=2))
