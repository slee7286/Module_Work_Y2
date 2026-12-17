from pathlib import Path
import base64
from html import escape
import json
import re
import subprocess
from PIL import Image

here = Path(__file__).resolve().parent
out = here.parent
micro = out.parents[3] / 'Microeconomics 2/source/project/presentation-review-2026-11-16'
katex = micro / 'main-handoff/support/webdeps/node_modules/katex'

def read(name): return (here/name).read_text()
def b64(p): return base64.b64encode(p.read_bytes()).decode('ascii')
def paragraphs(s): return ''.join(f'<p>{escape(p)}</p>' for p in s.split('\n\n'))

guide = read('concepts.html').replace('{{LICENCE}}',escape((katex/'LICENSE').read_text()))
expressions = re.findall(r'@@(.*?)@@',guide,re.S)
assert len(expressions)==6
node = '''const k=require(process.argv[1]); const fs=require('fs');
const equations=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(equations.map(t=>k.renderToString(t,{displayMode:true, output:'htmlAndMathml', throwOnError:true, strict:'error'}))));'''
math = json.loads(subprocess.run(['node','-e',node,str(katex)],input=json.dumps(expressions),text=True,capture_output=True,check=True).stdout)
chunks=iter(math)
guide=re.sub(r'@@(.*?)@@',lambda _:next(chunks),guide,flags=re.S)
fonts=set()
def font_url(match):
    filename=match.group(1); ext=filename.split('.')[-1]
    # Prefer WOFF2; fallback declarations are removed below, so don't embed duplicates.
    assert ext=='woff2'
    fonts.add(filename)
    return f'url(data:font/woff2;base64,{b64(katex/"dist"/"fonts"/filename)})'
css=(katex/'dist/katex.min.css').read_text()
css=re.sub(r',url\(fonts/[^)]*\.(?:woff|ttf)\) format\("[^\"]*"\)','',css)
css=re.sub(r'url\(fonts/([^)]*)\)',font_url,css)
slides=json.loads(read('slide-map.json'))
chapter_ids=['context','context','did','did','figure','table1','iv','iv','critique','policy','checks','checks','data','sources']
thumbs=sorted((here/'render').glob('slide-*.png'))
assert len(thumbs)==len(slides)==len(chapter_ids)==14
payload=[]
for d,chapter,img in zip(slides,chapter_ids,thumbs,strict=True):
    assert int(img.stem.split('-')[-1])==d['i']
    d['chapter']=chapter
    d['label']=f"B{d['i']-10}" if d['hidden'] else str(d['i'])
    d['keywords']=' '.join([d['title'],d['who'],d['source'],d['script'],*d.pop('native')]).lower()
    payload.append(f'<script type="application/octet-stream" id="preview-{d["i"]}">{b64(img)}</script>')
    assert Image.open(img).size==Image.open(thumbs[0]).size
for id_,ext,mime in [('deck-file','pptx','application/vnd.openxmlformats-officedocument.presentationml.presentation'),('pdf-file','pdf','application/pdf')]:
    p=out/f'A6-Econometrics-1-Final.{ext}'
    payload.append(f'<script type="application/octet-stream" id="{id_}" data-name="{p.name}" data-mime="{mime}">{b64(p)}</script>')
serial=json.dumps(slides,ensure_ascii=False).replace('<','\\u003c')
payload.append(f'<script type="application/json" id="slide-data">{serial}</script>')
print_order=''.join(f'<li><strong>{escape(d["who"])} · {escape(d["time"])} · {escape(d["title"])}</strong></li>' for d in slides if not d['hidden'])
rehearse=''.join(f'<article><div class="eyebrow">Slide {d["i"]} · {d["time"]}</div><h3>{escape(d["title"])}</h3>{paragraphs(d["script"])}<p><a href="#slides" data-go="{d["i"]}">Go to slide {d["i"]}</a></p></article>' for d in slides if d['who']=='Siheon')
names=[('context','The case'),('data','Panel and vote shares'),('did','DiD and fixed effects'),('figure','Read Figure 2'),('table1','Read Table 1'),('iv','Instrumental variables'),('critique','Two causal stories'),('checks','Robustness and code'),('policy','Policy limits'),('questions','Rehearsal questions'),('sources','Sources')]
toc=''.join(f'<a href="#{id_}">{name}</a>' for id_,name in names)
layout=read('reader-template.html')
w,h=Image.open(thumbs[0]).size
layout=layout.replace('width="1641" height="923"', f'width="{w}" height="{h}"')
context={'CSS':css+'\n'+read('reader.css'),'JS':read('reader.js'),'PRINT':print_order,'CONCEPTS':guide,'TOC':toc,'REHEARSE':rehearse,'DATA':'\n'.join(payload)}
result=re.sub(r'\{\{([A-Z]+)\}\}',lambda m:context[m.group(1)],layout)
assert '{{' not in result or all(f'{{{{{k}}}}}' not in result for k in context)
(out/'index.html').write_text(result)
print(f'Built standalone reader · {len(slides)} previews · {len(math)} equations · {len(fonts)} local fonts')
