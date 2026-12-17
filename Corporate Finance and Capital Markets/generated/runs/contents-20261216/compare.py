"""Isolate typesetting changes before committing to a template setting."""
from audit import fitz,prior,stem,here,Path,os,read
from module_knowledge.build import compile_pdf
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import shutil,sys
os.environ['NOTES_OFFLINE']='1'
def probe(case):
    pub=here/'book01'/'publication'
    template=(here/'book01/template.tex').read_text()
    text=(pub/(stem+'.tex')).read_text()
    if case=='local':
        text=text.replace(r'\setcounter{tocdepth}{2}',r'\setcounter{tocdepth}{1}').replace(r'\tableofcontents\endgroup',r'\setcounter{tocdepth}{2}\tableofcontents\endgroup\setcounter{tocdepth}{1}')
    if case=='font':
        text=text.replace(r'\tableofcontents\endgroup',r'\small\tableofcontents\endgroup')
    if case=='spacing':
        text=text.replace(r'\tableofcontents\endgroup',r'\setlength{\parskip}{3pt plus 0.5pt minus 1pt}\tableofcontents\endgroup')
    if case=='no-protrusion':
        text=text.replace(r'\tableofcontents\endgroup',r'\microtypesetup{protrusion=false}\tableofcontents\endgroup')
    if case=='preload':
        text=text.replace(r'\tableofcontents\endgroup',r'\setbox0=\hbox{\normalfont\normalsize X}\tableofcontents\endgroup')
    if case=='depth':text=text.replace(r'\setcounter{tocdepth}{2}',r'\setcounter{tocdepth}{1}')
    with TemporaryDirectory(prefix='cf-test-',dir=os.environ['TMPDIR']) as dest:
        work=Path(dest);src=work/(stem+'.tex');src.write_text(text);shutil.copytree(pub/'figures',work/'figures')
        result=compile_pdf(src);assert result['status']=='ok',result['status']
        d=fitz.open(src.with_suffix('.pdf'));o=fitz.open(prior/'publication'/(stem+'.pdf'));start=d.get_toc()[0][2]-1
        changes=[j+1 for j in range(min(len(d)-start,len(o)-3)) if d[j+start].get_text()!=o[j+3].get_text()]
        print(case,start,len(d)-start,changes[:20],flush=True)
with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(probe,sys.argv[1:]))
