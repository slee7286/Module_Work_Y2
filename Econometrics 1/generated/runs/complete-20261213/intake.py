"""Migrate the verified course fragments and preserve exact source and console lineage."""
from pathlib import Path
import json, re, shutil, hashlib, subprocess
import pymupdf as fitz
from module_knowledge.sources import check_note_input
base=Path(__file__).resolve().parent
module=base.parents[2]
snap=base/'snapshot'
snap.mkdir(exist_ok=True)
root=base.parent/'weeks-2-10-20261204'
weeks=[base.parent/'week-1-20261204']+[root/f'week-{i:02}' for i in range(2,11)]
ledger={}; lineage={}; figures=[]; blocks=[]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,doc): p.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
def put(src,dst):
    dst.parent.mkdir(exist_ok=True,parents=True)
    if not dst.exists(): shutil.copyfile(src,dst)
    assert sha(dst)==sha(src),dst
    return dst

def freeze(rel,src=None,digest=None):
    check_note_input(Path(rel),module)
    src=src or module/rel
    assert not src.is_symlink() and src.is_file(),src
    if digest: assert digest==sha(src),src
    dest=put(src,snap/rel)
    ledger[rel]={'sha256':sha(dest),'origin':str(src.relative_to(module)),'bytes':dest.stat().st_size}
    return dest
new={'solutions':'source/tutorials/Class 9/class09_solutions.pdf','paper':'source/exams/ExampleExam2026.pdf','key':'source/exams/ExamplExam2026_SuggestedAnswers.pdf'}
for rel in new.values(): freeze(rel)
for i,b in enumerate(weeks,1):
    m=json.loads((b/'source-manifest.json').read_text()); src=m.get('inputs',m.get('provided_inputs'))
    for k,v in src.items():
        check_note_input(Path(v['snapshot']),b)
        freeze(v['path'],b/v['snapshot'],v['sha256'])
    full=b/f'Econometrics_1_Week_{i}_FULL.tex'
    headings=re.findall(r'^\\section\{(Lecture|Class) (\d+): (.*?) \(([^()]+)\)\}',full.read_text(),re.M)
    assert len(headings)==(1 if i==10 else 2),headings
    for kind,num,title,date in headings:
        assert int(num)==i
        folder=base/f'{i:02}-{kind.lower()}'
        folder.mkdir(exist_ok=True)
        origin=b/('lecture.tex' if kind=='Lecture' else 'tutorial.tex')
        text=origin.read_text(); refs={k:v['path'] for k,v in src.items()}
        if i==9 and kind=='Class': refs.update(new)
        def inline(hit):
            opt,file=hit.groups(); check_note_input(Path(file),b)
            path=b/file
            if path.suffix.casefold()=='.r': assert sha(path)==src['code']['sha256']
            lines=path.read_text().splitlines(); vals=dict(x.split('=') for x in opt.split(','));a=int(vals.get('firstline',1));z=int(vals.get('lastline',len(lines)))
            blocks.append({'event':folder.name,'file':file,'sha256':sha(path),'lines':[a,z]})
            assert 1<=a<=z<=len(lines)
            code='\n'.join(lines[a-1:z]);assert '\\end{Verbatim}' not in code
            return '\\begin{Verbatim}[breaklines,fontsize='+vals['fontsize']+']\n'+code+'\n\\end{Verbatim}'
        text=re.sub(r'\\VerbatimInput\[([^\]]+)\]\{([^}]+)\}',inline,text)
        for file in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',text):
            check_note_input(Path(file),b); assert (b/file).resolve().is_relative_to(b)
            put(b/file,folder/file)
        if kind=='Class' and i==9:
            text=re.sub(r'(?m)^% Native transcription.*\n|^\\sourceinfo\{.*?\}\n','',text)
            text=text.replace('probabilites.', 'probabilities.').replace('Example exam question.','Logit, marginal effects and holiday demand')
            answers=iter(['coding','prices','probit'])
            text=re.sub(r'(?m)^\\sourcecite\{questions\}.*$',lambda h:h[0]+'\n\\input{'+next(answers)+'.tex}',text)
            text=text.replace('\\Needspace{12\\baselineskip}\n\\subsection{Algebraic','\\clearpage\n\\subsection{Algebraic').replace('\\Needspace{9\\baselineskip}\n\\subsection{Algebraic','\\clearpage\n\\subsection{Algebraic')
        if kind=='Class':
            tags={'Discussion Exercise 5.2:':3,'Algebraic Exercise 6.1:':1,'Coding Exercise 6.1:':5,'Algebraic Exercise 8.2:':2,'Coding Exercise 9.1:':6}
            for fragment,q in tags.items():
                text=re.sub(r'(?m)^\\subsection\{'+re.escape(fragment)+r'.*?\}$',lambda h:h[0]+'\\label{practice:'+str(q)+'}',text)
        # Continuing a single book: figures and code should not drift across event boundaries.
        text=text.rstrip()+'\n\\clearpage\n'
        if not (folder/'body.tex').exists(): (folder/'body.tex').write_text(text)
        lineage[folder.name]={'original':str(origin.relative_to(module)),'previous_sha256':sha(origin),'old_master':str(full.relative_to(module)),'label':kind,'number':i,'title':title,'date':date,'refs':refs}
exam=base/'11-exam';exam.mkdir(exist_ok=True)
lineage[exam.name]={'label':'Example exam','number':1,'date':'Autumn Term 2026','title':'Algebra, discussion and coding','refs':{s:new[s] for s in ['paper','key']}}
assert sha(snap/refs['slides'])==sha(weeks[-1]/src['slides']['snapshot'])
for loc in ('source/tutorials/Econometrics 1 Tutorial Questions.pdf',):assert sha(module/loc)==sha(snap/loc)
for f in [*module.joinpath('generated').glob('Econometrics_1_Weeks*.pdf'),module/'generated/index.html']:put(f,base/'previous'/f.name) if f.suffix=='.html' else None
save(base/'source-ledger.json',ledger);save(base/'lineage.json',lineage);save(base/'code-ledger.json',blocks)
# Preserve vector paths in the four diagrams. The original class plot is a self-contained Form.
ans=snap/new['key']; cls=snap/new['solutions']; dest=base/'09-class/holiday.pdf'
with fitz.open(cls) as doc:
    xref,name,_,bbox=next(row for row in doc[2].get_xobjects() if row[1]=='Im2' and row[2]==0)
    assert xref==50 and tuple(bbox)==(0,0,432,288)
    page=doc.new_page(width=432,height=288); c=doc.get_new_xref();doc.update_object(c,'<<>>');doc.update_stream(c,b'q /Plot Do Q')
    doc.xref_set_key(page.xref,'Resources',f'<< /XObject << /Plot {xref} 0 R >> >>');page.set_contents(c)
    doc.select([doc.page_count-1]);doc.save(dest,garbage=4,deflate=True)
    figures.append([new['solutions'],3,'Form 50',dest.name,sha(dest)])
with fitz.open(ans) as doc:
    info=doc[1].get_images(full=True);x=next(r[0] for r in info if r[2:4]==(1920,1052)); im=doc.extract_image(x); p=exam/('plane.'+im['ext']);p.write_bytes(im['image']);figures.append([new['key'],2,'image '+str(x),p.name,sha(p)])
for name,n,x,y,width,height in [('holiday',5,226,261,208,52),('connections',5,197,391,266,51),('timing',5,197,606,266,51),('tickets',6,197,234,266,51)]:
    dest=exam/(name+'.pdf');subprocess.run(['pdftocairo','-pdf','-f',str(n),'-l',str(n),'-r','72','-x',str(x),'-y',str(y),'-W',str(width),'-H',str(height),'-paperw',str(width),'-paperh',str(height),'-noshrink','-nocenter',str(ans),str(dest)],check=True)
    figures.append([new['key'],n,[x,y,width,height],dest.name,sha(dest)])
save(base/'figure-ledger.json',figures); print(len(ledger),'unique sources;',len(blocks),'code blocks;',len(lineage),'events;', [x[-2] for x in figures])
