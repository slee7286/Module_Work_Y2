"""Build the searchable, offline contents from the two verified PDF outlines."""
from audit import read,here,stem,sys,prior,generated
from html import escape as h
out=here/sys.argv[1]
editions=read(out/'verification.json')['editions']
study=editions['study'];cited=editions['_FULL']
previous=(prior/'index.html').read_text()
archive=previous[previous.index('<details><summary>Earlier editions'):previous.index('</body>')]
groups={1:'Theory and applications',16:'Tutorials and problem sets',26:'Calculation and examination guides',28:'Practice papers',33:'Textbook reading notes'}
chapters=[]
for a,b in zip(study['outline'],cited['outline'],strict=True):
    assert a[:2]==b[:2]
    if a[0]==1:chapters.append([])
    chapters[-1].append((*a,b[2]))
assert len(chapters)==34

def pages(title,p,q):
    return (f'<span class="pages"><a href="{stem}.pdf#page={p}" aria-label="{h(title)} — study PDF, page {p}">Study {p}</a>'
            f'<a href="{stem}_FULL.pdf#page={q}" aria-label="{h(title)} — cited PDF, page {q}">Cited {q}</a></span>')

body=[]
for i,items in enumerate(chapters,1):
    if i in groups:
        if i>1:body.append('</section>')
        body.append(f'<section><h2>{groups[i]}</h2>')
    _,title,p,q=items[0]; body.append(f'<article><details><summary><span>{h(title)}</span>{pages(title,p,q)}</summary><ol>')
    for depth,title2,p2,q2 in items[1:]:
        body.append(f'<li class="level{depth}"><span>{h(title2)}</span>{pages(title2,p2,q2)}</li>')
    body.append('</ol></details></article>')
body.append('</section>')
html='''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Corporate Finance and Capital Markets · 2026–27</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:63rem;padding:clamp(1rem,4vw,3rem) clamp(.9rem,3vw,2rem);font:17px/1.5 system-ui,sans-serif;color:#153249;background:white}header{font-size:.9rem;letter-spacing:.08em;font-weight:650;color:#006965}h1{max-width:23em;line-height:1.1;letter-spacing:-.028em;font-size:clamp(1.75rem,4vw,2.4rem);margin:.45em 0 .7em}h2{font-size:1.25rem;color:#006965;margin:1.7em 0 .45em}nav,.tools{display:flex;gap:.65em 1em;flex-wrap:wrap;align-items:center}nav a{display:block;padding:.62em .95em;border:1px solid #006965;border-radius:.35em;text-decoration:none}nav a:first-child{background:#006965;color:#fff}a,button{color:#006965;text-underline-offset:3px}a:hover,summary:hover,button:hover{color:#093f47;text-decoration:underline}nav a:hover{background:#e3f5f1;color:#153249}button,input{font:inherit}button{margin-left:auto;font-weight:550;background:none;padding:.25em .1em;border:none;cursor:pointer}summary{cursor:pointer}a:focus-visible,summary:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #e3a846;outline-offset:2px}input{display:block;width:100%;padding:.65em .9em;border:1px solid #7b9394;border-radius:.35em;background:#fcfefe;color:#153249}p{margin:1.2em 0 .8em;max-width:48em}.tools{font-size:.93rem;color:#405669;margin:.4em 0 0}.tools+main h2:first-child{margin-top:1.1em}article{border-top:1px solid #cfdcdb;position:relative}article summary{display:flex;gap:.55em;font-weight:600;padding:.88em 13.5rem .88em .2em;align-items:baseline;list-style:none}summary::-webkit-details-marker{display:none}article summary:before{content:'›';display:inline-block;font-size:1.25em;line-height:1;color:#006965;font-weight:500;transform-origin:50% 60%}article details[open] summary:before{transform:rotate(90deg)}article> .pages{position:absolute;right:0;top:.9rem}ol{padding:0 0 .6rem;margin:0;list-style:none}li{display:flex;justify-content:space-between;gap:1rem;padding:.46rem 0 .46rem 1.55rem;align-items:baseline}li.level2{background:#f0f7f6;font-weight:570}li.level3{padding-left:2.75rem;color:#344f62;font-size:1rem}li.level3+li.level3{border-top:1px solid #ecf0ef}.pages{display:grid;grid-template-columns:6rem 6rem;flex-shrink:0;font-variant-numeric:tabular-nums;font-size:.93rem;font-weight:500;text-align:right}.pages a{padding:.2em .35em;white-space:nowrap}body>details{margin-top:2.2em}footer{border-top:1px solid #cfdcdb;margin-top:1.8em;padding-top:1.1em;font-size:.9rem;color:#405669}[hidden]{display:none!important}
article summary{display:grid;grid-template-columns:.8em minmax(0,1fr) 12rem;padding:.78em 0 .78em .2em}summary .pages{align-self:start}
@media(max-width:690px){body{font-size:16px}nav{gap:.55em}nav a{font-size:.95rem;padding:.55em .7em}article summary{grid-template-columns:.65em minmax(0,1fr);row-gap:.15em;padding:.85rem 0 .4rem}summary .pages{grid-column:2}li{display:block;padding:.6em .35em .5em .85em}li.level3{padding-left:1.45em}.pages{display:flex;gap:.8rem;text-align:left;flex-wrap:wrap}.pages a{padding:.35em 0}.tools{gap:.4em}h2{font-size:1.1rem}.tools button{margin-left:0}#count{margin-right:auto}}
@media print{input,.tools,nav,body>details{display:none}article{break-inside:avoid}}
</style></head><body><header>BUSI50004 · 2026–27</header><h1>Corporate Finance and Capital Markets</h1>'''
html+=f'''<nav aria-label="Editions"><a href="{stem}.pdf">Study book · {study['pages']} pages</a><a href="{stem}_FULL.pdf">Cited edition · {cited['pages']} pages</a><a href="{stem}_LaTeX.zip">Editable LaTeX</a></nav>
<p>Expand a chapter to see its topics and worked questions. The links use PDF page numbers, including the cover and contents.</p>
<input type="search" id="query" aria-label="Search topics and questions" placeholder="Search topics and questions" autocomplete="off">
<div class="tools"><span id="count" role="status">34 chapters</span><button id="expand" hidden>Expand all</button></div>
<main>{''.join(body)}</main>{archive}'''
html+='''<script>
const chapters=[...document.querySelectorAll('article')], field=document.querySelector('#query'),count=document.querySelector('#count'),button=document.querySelector('#expand');
const normal=s=>s.normalize('NFKC').toLowerCase().replace(/[’‘]/g,"'").replace(/[–—]/g,'-');
const title=el=>normal(el.querySelector('span').textContent);
let saved=null;
function toggleLabel(){button.textContent=chapters.every(c=>c.hidden||c.querySelector('details').open)?'Collapse all':'Expand all'}
function filter(){const query=normal(field.value.trim()), words=query.split(/\\s+/);let n=0;
 if(query && !saved)saved=chapters.map(c=>c.querySelector('details').open);
 chapters.forEach((c,i)=>{const d=c.querySelector('details');const head=title(c.querySelector('summary'));const matches=s=>words.every(w=>s.includes(w));let section='',parent=null,found=matches(head);
 for(const row of c.querySelectorAll('li')){if(row.classList.contains('level2')){parent=row;section=title(row)}
 const hit=matches(head+' '+section+' '+title(row));row.hidden=!hit;if(hit){found=true;if(parent)parent.hidden=false}}
 c.hidden=!found;if(found)n++;if(query)d.open=found;else if(saved)d.open=saved[i];});
 if(!query)saved=null;for(const s of document.querySelectorAll('main section'))s.hidden=!s.querySelector('article:not([hidden])');
 count.textContent=n===0?'No matches. Try another term.':n+(query?' matching':'')+(n===1?' chapter':' chapters');button.hidden=n===0;toggleLabel()}
button.onclick=()=>{const open=button.textContent==='Expand all';for(const c of chapters)if(!c.hidden)c.querySelector('details').open=open;toggleLabel()};
for(const c of chapters)c.querySelector('details').addEventListener('toggle',toggleLabel);field.addEventListener('input',filter);filter();
</script></body></html>'''
(out/'index.html').write_text(html+'\n')
print('Web index',len(chapters),'chapters,',len(study['outline']),'destinations per edition')
