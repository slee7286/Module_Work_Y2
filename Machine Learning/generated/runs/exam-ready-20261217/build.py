"""Rebuild a new edition from the reviewed components, preserving the prior evidence chain."""
from pathlib import Path
import json,re,sys,os,shutil,hashlib
from concurrent.futures import ThreadPoolExecutor
from module_knowledge.latex import combine_latex_notes
from module_knowledge.build import compile_pdf,inspect_pdf
import pymupdf
root=Path(sys.argv[1]).resolve(); module=root.parents[2]
def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(p):
    x=p.relative_to(module)
    assert not {'project','projects'}.intersection(v.casefold() for v in x.parts[:-1]) and not p.is_symlink() and p.resolve()==p,p
    return p
cfg=read(root/'revision.json'); old=check(Path(cfg['base'])); stem=cfg['stem']
out=root/sys.argv[2]; out.mkdir(exist_ok=False)
for rel,digest in cfg['inventory'].items():
    src=check(module/rel);assert sha(src)==digest,rel
    if src.name in ('mocka_solution.pdf','mock_b_solution.pdf'):
        snap=root/'snapshot'/rel;snap.parent.mkdir(exist_ok=True,parents=True)
        if not snap.exists():shutil.copyfile(src,snap)
        assert sha(snap)==digest
assets={}
for where,dirs,files in os.walk(check(old/'figures')):
    dirs[:]=[d for d in dirs if d.casefold() not in ('project','projects')]
    for f in files:
        p=check(Path(where)/f);rel=p.relative_to(old);dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dest);assets[str(rel)]=sha(p);assert sha(dest)==assets[str(rel)]
save(out/'assets.json',assets)
masters=[]; changes=cfg['changes'];chk=(root/'checklist.tex').read_text()
for full,suffix in enumerate(['','_FULL']):
    name=stem+suffix; meta=read(old/(name+'.evidence.json')); assert sha(old/(name+'.tex'))==meta['output_sha256']
    t=Path(meta['template']);assert sha(t)==meta['template_sha256']; template=t.read_text()
    header=chk.replace('@@citation@@',r'\sourceinfo{'+cfg['citation']+'}' if full else '')
    template=template.replace(r'\end{titlepage}',r'\par\medskip\noindent\hyperlink{examguide}{\textbf{Open the final exam checklist}}\par\end{titlepage}').replace(r'\pagenumbering{roman}',r'\pagenumbering{roman}'+'\n'+header+'\n')
    temp=out/('template'+suffix+'.tex');temp.write_text(template)
    counts=[0]*len(changes); comps=[]
    for c in meta['components']:
        p=check(Path(c['path'])); assert p.parent==old and sha(p)==c['sha256'];ev=check(Path(c['evidence'])); prev=read(ev)
        raw=p.read_text(); edits=[];sources=list(prev['sources'])
        for j,z in enumerate(changes):
            if not z['counts'][full]:continue
            n=raw.count(z['old']);counts[j]+=n
            if n:
                raw=raw.replace(z['old'],z['new']);edits.append(j)
                if z['source'].startswith(('mocka_solution.pdf','mock_b_solution.pdf')):
                    k,pp=z['source'].split(' pp. ');rel='source/exams/finals/'+k
                    sources.append({'path':rel[7:],'locator':'pp. '+pp,'sha256':cfg['inventory'][rel]})
        dest=out/p.name;dest.write_text(raw);comps.append(dest)
        body=re.search(r'\\clearpage\s*\\pagenumbering\{arabic\}\s*(.*?)\\end\{document\}\s*$',raw,re.S).group(1)
        bp=dest.with_suffix('.body.tex');bp.write_text(body)
        save(dest.with_suffix('.evidence.json'),dict(format='latex',module=meta['module'],title=prev.get('title',p.stem),sources=sources,body=str(bp),body_sha256=sha(bp),output_sha256=sha(dest),inherited_component=c,inherited_evidence_sha256=sha(ev),revision=str(root/'revision.json'),revision_sha256=sha(root/'revision.json'),change_indices=edits))
    assert counts==[z['counts'][full]for z in changes],counts
    tex=out/(name+'.tex'); combine_latex_notes(comps,tex,module=meta['module'],academic_year=meta['academic_year'],title=meta['title'],template_path=temp,include_sources=bool(full));masters.append(tex)
    original=(old/(name+'.tex')).read_text();rev=tex.read_text()
    for cmd in ('section','includegraphics','begin{Verbatim}','begin{verbatim}','begin{lstlisting}'):
        assert original.count('\\'+cmd)==rev.count('\\'+cmd),(cmd,original.count('\\'+cmd),rev.count('\\'+cmd))
    assert '/home/' not in rev and 'Final exam checklist' in rev
    for bad in ['not separate keys','not an official marking scheme','\\mathrm{GAF}(n,g,r)','the intercept shift about $0.3$','no oral worked solution supplied','lecture and tutorial content is examinable.']:
        assert bad not in rev,bad
    assert all(rev.count('Worked solution '+q)==1 for q in cfg['key_ranges'])
    if cfg['key_ranges']:assert rev.count('Supplied answer in brief.')==8
print('prepared',len(assets),len(changes),flush=True)
if 'stage' in sys.argv:sys.exit(0)
os.environ['NOTES_OFFLINE']='1'
with ThreadPoolExecutor(2)as pool:results=list(pool.map(compile_pdf,masters))
for f,r in enumerate(results):
    if r['status']!='ok':print(r['log'][-750:]);continue
    pdf=Path(r['pdf']);audit=inspect_pdf(pdf,full=bool(f),anchors=[])
    with pymupdf.open(pdf) as d:
        assert 'Final exam checklist' in d[1].get_text() and 'Contents' in d[2].get_text() and d.get_toc()[0][2]>=4
        assert all(0<q[2]<=len(d)for q in d.get_toc())
        audit['links']=sum(len(p.get_links())for p in d);audit['outline']=len(d.get_toc())
        assert len(d[0].get_links())>=1 and len(d[1].get_links())>=1
    r['audit']=audit;print(f,audit['pages'],audit['outline'],len(audit['issues']),audit['issues'][:5])
save(out/'build-report.json',results)
assert all(r['status']=='ok' and not r['audit']['issues']for r in results)
