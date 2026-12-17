"""Create a self-contained editable LaTeX bundle. Verify independent extraction and compilation before publication."""
from pathlib import Path as P
import sys,os,zipfile,tempfile,re,json,hashlib,shutil
import pymupdf as f
from assemble import r,name,load,dump
from module_knowledge.build import compile_notes
out=r/sys.argv[1];checks=load(out/'verification.json');assert not checks['issues'] and checks['complete'];assert checks['available_paths']==checks['cited_paths']
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
package=out/(name+'_LaTeX.zip');editions=[name,name+'_FULL'];docs=[out/(stem+'.tex') for stem in editions];assets=sorted(set(x for p in docs for x in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}',p.read_text())))
assert all(x.startswith('figures/') and '..' not in x and (out/x).stem==sha(out/x) for x in assets)
assert not any(re.search(r'\\(?:input|include)\b|/home/',p.read_text()) for p in docs)
with zipfile.ZipFile(package,'x',compression=zipfile.ZIP_DEFLATED) as pack:
    for p in docs+[out/x for x in assets]:pack.write(p,p.relative_to(out).as_posix())
    pack.writestr('README.txt','Microeconomics 2 | 2026–27\n\nOpen Microeconomics_2_Complete.tex for the study edition or Microeconomics_2_Complete_FULL.tex for citations. Keep figures/ beside them. Each TeX file contains its entire edition. These are reconstructed study notes, not original instructor TeX.\n\nUse Tectonic 0.17 or XeLaTeX with the fonts Liberation Serif, Liberation Sans and Nimbus Sans installed. From this extracted directory, run e.g. tectonic --reruns 2 Microeconomics_2_Complete.tex. With XeLaTeX repeat until the table of contents and cross-references settle.\n')
os.environ['NOTES_OFFLINE']='1'
with zipfile.ZipFile(package) as pack,tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as td:
    q=P(td);assert not pack.testzip();pack.extractall(q);assert all(sha(p)==sha(q/p.relative_to(out)) for p in docs+[out/x for x in assets]); original=load(out/'build-report.json'); report={'artifacts':[dict(tex=str(q/P(a['tex']).name),full=a['full'],reading_checks=a['reading_checks'],cited=a['cited']) for a in original['artifacts'][-2:]]}; compile_notes(report)
    results={}
    for doc in report['artifacts']:
        pp=P(doc['pdf']); print(pp.name,doc.get('pages'),doc.get('issues'));assert not doc['issues'];old=f.open(out/pp.name);new=f.open(pp);assert len(old)==len(new) and old.get_toc()==new.get_toc()
        assert all(x.get_text()==y.get_text() for x,y in zip(old,new));compare=[hashlib.sha256(p.get_pixmap(matrix=f.Matrix(.5,.5),colorspace=f.csGRAY).samples).hexdigest() for p in new];assert compare==load(out/'page-checks.json')[pp.stem]['renders'];results[pp.name]={'pages':len(new),'toc_text_and_renders_identical':True}
    dump(out/'bundle-checks.json',{'sha256':sha(package),'files':len(pack.namelist()),'assets':len(assets),'rebuild':results});print('Figures:',len(assets),'archive bytes:',package.stat().st_size)
