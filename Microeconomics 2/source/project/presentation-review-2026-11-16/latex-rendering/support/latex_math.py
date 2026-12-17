"""Local LaTeX/KaTeX typesetting for authored presentation HTML, with text conservation."""
from __future__ import annotations
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
from urllib.parse import quote
import json,os,re,shutil,subprocess
from bs4 import BeautifulSoup,Comment,NavigableString
ROOT=Path(__file__).resolve().parents[2]
SUP=Path(__file__).resolve().parent
ASSETS=ROOT/'latex-rendering/assets'
KATEX=ROOT/'main-handoff/support/webdeps/node_modules/katex'
CACHE=SUP/'render-cache.json'
EXCLUDED={'script','style','annotation','math','svg','a'}
GREEK={'α':r'\alpha','π':r'\pi','γ':r'\gamma','λ':r'\lambda','δ':r'\delta','ε':r'\varepsilon','κ':r'\kappa','η':r'\eta','Δ':r'\Delta','∂':r'\partial'}

def assets():
    ASSETS.mkdir(parents=True,exist_ok=True)
    shutil.copy2(KATEX/'dist/katex.min.css',ASSETS/'katex.min.css')
    shutil.copy2(KATEX/'LICENSE',ASSETS/'KATEX-LICENSE.txt')
    shutil.copytree(KATEX/'dist/fonts',ASSETS/'fonts',dirs_exist_ok=True)
    css='''/* Local LaTeX reader styles: preserve page width, not arbitrary math wrapping. */
.latex-inline{display:inline-block;max-width:100%;vertical-align:-.12em;overflow-x:auto;overflow-y:hidden;line-height:normal;white-space:nowrap;scrollbar-width:thin}
.latex-inline>.katex{font-size:1.08em;white-space:nowrap}
.latex-display,.math-display{display:block;box-sizing:border-box;width:100%;max-width:100%;min-width:0;overflow-x:auto;overflow-y:hidden;padding:.8em 1em;margin:1.05em 0;background:#f2f7f5;border-left:3px solid #137c79;line-height:1.35;scrollbar-width:thin}
.latex-display .katex-display,.math-display .katex-display{margin:.35em 0;text-align:left}
.latex-display .katex-display>.katex,.math-display .katex-display>.katex{display:block;white-space:nowrap;text-align:left}
.latex-display .katex,.math-display .katex{font-size:1.14em}
.latex-note-copy{box-sizing:border-box;max-width:100%;min-width:0;white-space:pre-wrap;overflow-wrap:anywhere;font:17px/1.65 system-ui,sans-serif;background:#f3f6f6;padding:20px}
.latex-note-copy .latex-display{white-space:normal}
.latex-panel{margin:18px 0 22px;padding:14px 18px;background:#fff;border:1px solid #d5e3df;border-radius:8px;min-width:0;max-width:100%;box-sizing:border-box}
.latex-panel>p{margin:0 0 8px;font:600 16px/1.4 system-ui,sans-serif;color:#116d63}
.latex-panel .latex-display:last-child{margin-bottom:0}
@media(max-width:650px){.latex-display,.math-display{padding:.65em .65em}.latex-panel{padding:12px}.latex-note-copy{padding:12px}.latex-display .katex,.math-display .katex{font-size:1.06em}}
@media print{.latex-inline,.latex-display,.math-display{overflow:visible}.latex-panel{break-inside:avoid}.latex-display{background:transparent}}
'''
    (ASSETS/'latex-reader.css').write_text(css,encoding='utf-8')

def registry(extra=None):
    merged={}
    for name in ([] if extra is not None else ['expression-registry.json','base-expressions.json']):
        file=SUP/name
        if file.is_file():
            for row in json.loads(file.read_text()):merged[row['source']]=row
    if extra is not None:merged={r['source']:r for r in extra}
    for row in merged.values():
        if not row['source'].strip() or not row['latex'].strip():raise ValueError('Empty math registry entry')
    return merged

def compile_tex(requests):
    """Batch only uncached expressions; fail on invalid LaTeX instead of showing red fallback text."""
    data=json.loads(CACHE.read_text()) if CACHE.exists() else {}
    missing=[]
    for tex,display in dict.fromkeys(requests):
        key=json.dumps([tex,bool(display)],ensure_ascii=False)
        if key not in data:missing.append({'latex':tex,'display':bool(display),'key':key})
    if missing:
        script="const fs=require('fs'),k=require(process.argv[1]);const a=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(a.map(x=>({key:x.key,html:k.renderToString(x.latex,{displayMode:x.display,throwOnError:true,trust:false,strict:'error',output:'htmlAndMathml'})}))));"
        run=subprocess.run(['node','-e',script,str(KATEX)],input=json.dumps(missing),capture_output=True,text=True,check=False)
        if run.returncode:raise RuntimeError('LaTeX compilation failed: '+run.stderr)
        for row in json.loads(run.stdout):data[row['key']]=row['html']
        CACHE.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    return {(t,bool(d)):data[json.dumps([t,bool(d)],ensure_ascii=False)] for t,d in requests}

def logical_text(soup):
    """Recover the exact pre-typesetting body, including original formula spellings."""
    body=deepcopy(soup.body if soup.body else soup)
    for tag in list(body.select('[data-latex-added]')):tag.decompose()
    for tag in list(body.select('[data-math-original]')):
        if tag.parent is not None:tag.replace_with(NavigableString(tag['data-math-original']))
    for tag in list(body.select('.katex')):
        if tag.parent is None or tag.find_parent(class_='katex'):continue
        annotation=tag.find('annotation',encoding='application/x-tex')
        tag.replace_with(NavigableString('EXISTING-TEX['+(annotation.get_text() if annotation else '')+']'))
    for tag in body.find_all(['script','style']):tag.decompose()
    return body.get_text()

def skipped(node):
    for parent in node.parents:
        if parent.name in EXCLUDED or parent.has_attr('data-math-original') or parent.has_attr('data-latex-added') or 'katex' in parent.get('class',[]):return True
    return False

def exact_pattern(source):
    # Exact inspected strings, with word boundaries so variables cannot damage filenames/prose.
    pattern=re.escape(source)
    if source[0].isalnum() or source[0]=='_':pattern=r'(?<![\w])'+pattern
    if source[-1].isalnum() or source[-1]=='_':pattern+=r'(?![\w])'
    return pattern

def math_node(soup,source,tex,display):
    tag=soup.new_tag('span',attrs={'class':'latex-display' if display else 'latex-inline','data-math-original':source,'data-latex':tex,'data-display':'true' if display else 'false'})
    return tag

# These panels restate actual current slide equations, not a replacement visual preview.
PANELS={int(k):v for k,v in json.loads((SUP/'slide-panels.json').read_text()).items()}
REFLOWS={re.sub(r'\s+',' ',r['source']).strip():r['latex'] for r in json.loads((SUP/'tex-reflow.json').read_text())}

def render_html(text,page,entries=None,add_panels=True):
    soup=BeautifulSoup(text,'html.parser');before=logical_text(soup);rules=registry(entries);changes=[];pending=[]
    # Repair only the inspected emphasis accident; preserve its visible notation, not invented stars.
    for italic in list(soup.find_all('em')):
        if italic.get_text().startswith('(c)=3c/2.') and italic.get_text().endswith('sets w'):
            italic.unwrap()
    soup.smooth()
    # Reflow previously typeset long equations without losing their exact original source.
    for old_math in list(soup.select('.katex')):
        if old_math.find_parent(attrs={'data-math-original':True}):continue
        annotation=old_math.find('annotation',encoding='application/x-tex')
        if annotation is None:continue
        original_tex=annotation.get_text();key=re.sub(r'\s+',' ',original_tex).strip()
        if key not in REFLOWS:continue
        target=old_math.find_parent(class_='math-display') or old_math.find_parent(class_='katex-display') or old_math
        source=logical_text(target);tex=REFLOWS[key]
        tag=math_node(soup,source,tex,True);tag['data-latex-original']=original_tex
        target.replace_with(tag);pending.append((tag,tex,True))
        changes.append({'source':source,'latex':tex,'display':True,'context':'existing-katex-reflow'})
    # Paths and actual code blocks stay verbatim. In this corpus pre elements are preparation notes.
    for pre in soup.find_all('pre'):
        if pre.find('code'):continue
        pre.name='div';pre['class']=list(pre.get('class',[]))+['latex-note-copy']
    safe_variables={'m','c','p','q','w','b','h','d','i','j','x','L','G','D','alpha','pi','Lbar'}
    big={s:r for s,r in rules.items() if not r.get('code_only') and not (re.fullmatch(r'[A-Za-z]{1,4}',s) and s not in safe_variables)}
    regex=re.compile('|'.join('('+exact_pattern(s)+')' for s in sorted(big,key=len,reverse=True))) if big else None
    # Known registry matches are selected longest-first. TeX delimiters are explicit and never use dollar signs.
    delimiters=re.compile(r'\\\[(.*?)\\\]|\\\((.*?)\\\)',re.S)
    for node in list(soup.find_all(string=True)):
        if isinstance(node,Comment) or skipped(node) or not str(node).strip():continue
        value=str(node);parent=node.parent
        if parent.name=='code':
            row=rules.get(value)
            if row:
                display=bool(row.get('display')) and parent.parent.name=='p' and parent.parent.get_text().strip(' .;\n\t')==value.strip(' .;\n\t')
                tag=math_node(soup,value,row['latex'],display);parent.replace_with(tag);pending.append((tag,row['latex'],display));changes.append({'source':value,'latex':row['latex'],'display':display,'context':'code'})
            continue
        found=[]
        for match in delimiters.finditer(value):found.append((match.start(),match.end(),match.group(0),match.group(1) or match.group(2),match.group(1) is not None))
        if regex:
            for match in regex.finditer(value):
                if any(match.start()<b and match.end()>a for a,b,*_ in found):continue
                source=match.group(0);row=big[source]
                # Only promote a whole paragraph/standalone note line; never break ordinary running speech.
                line_start=value.rfind('\n',0,match.start())+1;line_end=value.find('\n',match.end());line_end=len(value) if line_end<0 else line_end
                alone=not value[line_start:match.start()].strip() and not value[match.end():line_end].strip(' .;\t')
                display=bool(row.get('display')) and alone and parent.name not in ['h1','h2','h3','h4','td','th','strong','b','em']
                end=match.end();tex=row['latex']
                if display and end<len(value) and value[end] in '.;' and not value[end+1:line_end].strip():
                    source+=value[end];tex+=r'\mathpunct{'+value[end]+'}';end+=1
                found.append((match.start(),end,source,tex,display))
        if not found:continue
        parts=[];pos=0
        for start,end,source,tex,display in sorted(found):
            if start<pos:continue
            if start>pos:parts.append(NavigableString(value[pos:start]))
            tag=math_node(soup,source,tex,display);parts.append(tag);pending.append((tag,tex,display));changes.append({'source':source,'latex':tex,'display':display,'context':parent.name});pos=end
        if pos<len(value):parts.append(NavigableString(value[pos:]))
        for item in parts:node.insert_before(item)
        node.extract()
    panels=0
    if add_panels and page.parent.name=='math-expansion' and page.name=='index.html':
        for number,equations in PANELS.items():
            card=soup.find('article',id=str(number))
            if card is None or card.select_one('[data-latex-added="panel"]'):continue
            panel=soup.new_tag('section',attrs={'class':'latex-panel','data-latex-added':'panel'});caption=soup.new_tag('p');caption.string='Equations — LaTeX view (same teaching model)';panel.append(caption)
            for tex in equations:
                tag=soup.new_tag('span',attrs={'class':'latex-display','data-latex':tex,'data-display':'true'});panel.append(tag);pending.append((tag,tex,True))
            image=card.find('img');image.insert_after(panel);panels+=1
    compiled=compile_tex([(tex,display) for _,tex,display in pending])
    for tag,tex,display in pending:
        fragment=BeautifulSoup(compiled[(tex,bool(display))],'html.parser')
        for child in list(fragment.contents):tag.append(child)
    if logical_text(soup)!=before:raise AssertionError('Non-math source text changed in '+str(page))
    if pending or soup.select_one('.katex'):
        head=soup.head
        if head is None:
            head=soup.new_tag('head');(soup.html if soup.html else soup).insert(0,head)
        for old in list(soup.find_all('link',href=True)):
            if old['href'].endswith(('katex.min.css','latex-reader.css')):old.decompose()
        for name in ['katex.min.css','latex-reader.css']:
            href=quote(os.path.relpath(ASSETS/name,page.parent),safe='/');head.append(soup.new_tag('link',rel='stylesheet',href=href))
    return str(soup),{'page':str(page.relative_to(ROOT)) if page.is_relative_to(ROOT) else str(page),'converted':len(changes),'existing_or_new_math':len(soup.select('.katex')),'display':len(soup.select('.latex-display')),'added_equation_panels':panels,'logical_source_sha256':sha256(before.encode()).hexdigest(),'conserved_non_math_text':True,'conversions':changes}

def authored_paths(folder):
    folder=Path(folder).resolve()
    # The separately delivered single-file guide already embeds its own math/fonts.
    return [ROOT/'index.html'] if folder==ROOT else sorted(folder.glob('*.html'))

def render_folder(folder,entries=None):
    assets();results=[]
    for page in authored_paths(folder):
        html,result=render_html(page.read_text(),page,entries)
        page.write_text(html,encoding='utf-8');results.append(result)
    (SUP/('report-'+Path(folder).name+'.json')).write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
    return results

if __name__=='__main__':
    compile_tex([(r['latex'],bool(r.get('display'))) for r in registry().values()])
    results=[]
    for folder in ['', 'main-handoff','math-expansion','formatting-update','outcome-update']:results+=render_folder(ROOT/folder)
    report={'pages':len(results),'math_expressions':sum(r['existing_or_new_math'] for r in results),'new_conversions':sum(r['converted'] for r in results),'panels':sum(r['added_equation_panels'] for r in results),'details':results,'offline':True,'engine':'KaTeX HTML+MathML from LaTeX; local CSS/fonts; strict compilation'}
    (SUP/'conversion-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in report.items() if k!='details'},indent=2))
