"""Build Week 4 from frozen, independently authored native-LaTeX fragments."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import pymupdf
from module_knowledge.latex import render_latex, combine_latex_notes

ROOT=Path(__file__).resolve().parent
MODULE=ROOT.parents[2]
PROJECT=Path('/home/siheon/projects/module-knowledge')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')


def assets_for(kind,body):
    items=[]
    for match in re.finditer(r'\\includegraphics(?:\[[^]]*\])?\{(?:\\detokenize\{([^{}]+)\}|([^{}]+))\}',body):
        p=Path(match[1] or match[2])
        if not p.is_absolute():p=ROOT/p if p.parts[0]==kind else ROOT/kind/p
        p=p.resolve()
        assert p.is_relative_to((ROOT/kind).resolve()),p
        assert p.is_file(),p
        assert 'source-renders' not in p.parts,p
        if str(p) not in {x['path'] for x in items}:items.append({'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size})
    return items


def main():
    records=json.loads((ROOT/'source-manifest.json').read_text())
    assert len(records)==7
    prior=ROOT.parent/'week-3-20261108T170934Z/snapshot/source/tutorials/2026-10-22_03/PS2-1.pdf'
    dependency=ROOT/'snapshot/source/tutorials/2026-10-22_03/PS2-1.pdf'
    dependency.parent.mkdir(parents=True,exist_ok=True)
    if not dependency.exists():dependency.write_bytes(prior.read_bytes())
    assert sha(dependency)==sha(prior)
    with pymupdf.open(dependency) as doc:pages=len(doc)
    records.append({'path':'source/tutorials/2026-10-22_03/PS2-1.pdf','component':'tutorial','pages':pages,'sha256':sha(dependency),'scope':'Prior authorised PS2 question dependency; current-week source pages counted separately'})
    for record in records:
        assert sha(ROOT/'snapshot'/record['path'])==record['sha256']
        assert sha(MODULE/record['path'])==record['sha256']
    assert sha(ROOT/'authoring-contract/note-preferences.json')==sha(PROJECT/'config/note-preferences.json'),'Preference policy changed; do not mix policies mid-run'
    preferences=json.loads((ROOT/'preferences-snapshot.json').read_text())
    sources={r['path'] for r in records}
    inventory=[]
    for p in sorted((MODULE/'source').rglob('*')):
        if p.is_file():
            relative=p.relative_to(MODULE).as_posix()
            inventory.append({'path':relative,'status':'selected' if relative in sources else 'excluded',
                              'reason':'Authorised Week 4 event folders' if relative in sources else 'Outside this explicitly authorised week; whole-course/midterm or later-week sources are not silently included'})
    save(ROOT/'input-inventory.json',{'selected_count':len(sources),'sources':inventory,'weeks':[4],
         'scope_evidence':['Week 4 lecture/tutorial folders; all supplementary notes and PS3 included.'],
         'dates':'26 and 29 October 2026 are event-folder dates, not independently verified timetable dates',
         'scope_qualification':'Note 4 reputation is non-assessed. PS3 answers are independently worked, not supplied official solutions.'})
    components={'full':[],'clean':[]}
    all_assets=[]
    for kind,title,date in [('lecture','Oligopoly and sequential games','26 October 2026'),
                            ('tutorial','Identification, games and Problem Set 3','29 October 2026')]:
        folder=ROOT/kind;body_path=folder/'body.tex';body=body_path.read_text()
        assert len(body)>2000,body_path
        if kind=='lecture':
            body='\n'.join(r'\sourcecite{\detokenize{'+r['path']+'}}{'+('physical pp. 1--'+str(r['pages']) if 'pages' in r else 'lines 1--'+str(r['lines']))+'}' for r in records if r['component']==kind)+'\n'+body
        # Shared renderer owns the event heading; avoid duplicate numbered sections.
        body=re.sub(r'\\section\{Week 4 (?:lecture|tutorial):[^{}]+\}\s*','',body,count=1)
        fragment_dependencies=[]
        def expand_input(match):
            target=(ROOT/match[1]).resolve()
            assert target.is_relative_to(folder.resolve()) and target.is_file(),target
            fragment_dependencies.append({'path':str(target),'sha256':sha(target)})
            fragment=target.read_text()
            return re.sub(r'\\input\{([^{}]+)\}',expand_input,fragment)
        body=re.sub(r'\\input\{([^{}]+)\}',expand_input,body)
        if kind=='tutorial':
            body=body.replace(r'\Needspace{38\baselineskip}',r'\Needspace{28\baselineskip}')
            body=re.sub(r'(\\noindent\\textbf\{Original supplied Figure [123]:[^\n]+\n.*?\\end\{center\})',lambda match:r'\noindent\begin{minipage}{\linewidth}'+'\n'+match[1]+'\n'+r'\end{minipage}'+'\n',body,flags=re.S)
        # Split only this independently authored explanation, never supplied code/questions.
        body=body.replace(
            r'N_p\sim\operatorname{Binomial}(10000,0.6^p),\quad'+'\n'+r'\mathbb E[N_p]=10000(0.6)^p,\quad'+'\n'+r'\operatorname{Var}\!\left(\frac1{100}\sum_{s=1}^{100}N_{p,s}\right)=\frac{10000(0.6)^p(1-0.6^p)}{100}.',
            r'\begin{aligned}'+'\n'+r'N_p&\sim\operatorname{Binomial}(10000,0.6^p),\qquad \mathbb E[N_p]=10000(0.6)^p,\\'+'\n'+r'\operatorname{Var}\!\left(\frac1{100}\sum_{s=1}^{100}N_{p,s}\right)&=\frac{10000(0.6)^p(1-0.6^p)}{100}.'+'\n'+r'\end{aligned}')
        body=re.sub(r'(\\paragraph\{[^{}]+\})',lambda m:m[1]+r'\mbox{}\par',body)
        body=body.replace(r'R(y)=P_D(y)y,\qquad',r'R(y)=P_D(y)y,\quad')
        assert r'\documentclass' not in body and r'\begin{document}' not in body,body_path
        body=re.sub(r'\\sourcecite\{\\nolinkurl\{([^{}]+)\}\}',lambda m:r'\sourcecite{\detokenize{'+m[1]+'}}',body)
        body=re.sub(r'\\sourcecite\{(source/[^{}]+)\}',lambda m:r'\sourcecite{\detokenize{'+m[1]+'}}',body)
        cited=re.findall(r'\\sourcecite\{\\detokenize\{([^{}]+)\}\}\{[^{}]+\}',body)
        assert set(cited)<=sources,(kind,set(cited)-sources)
        assets=assets_for(kind,body);all_assets.extend(assets)
        for asset in assets:
            relative=Path(asset['path']).relative_to(ROOT).as_posix()
            body=body.replace('{'+relative+'}','{'+asset['path']+'}')
        (folder/'assembled-body.tex').write_text(body)
        relevant=[r for r in records if r['component']==kind]
        chapter={'number':4,'title':title,'date':date,'body_file':'assembled-body.tex',
                 'sources':[{'path':r['path'],'locator':f"physical PDF pp.1--{r['pages']}" if 'pages' in r else f"lines 1--{r['lines']}"} for r in relevant],
                 'review_flags':['Teaching date follows the staged event folder; no independent timetable was supplied.']+(['No supplied PS3 solutions in scope; independent practice answers are labelled nonofficial.'] if kind=='tutorial' else [])}
        manifest={'module':'Microeconomics 2','title':f'Microeconomics 2 — Week 4 {kind.title()}',
                  'academic_year':'2026--27','lectures':[chapter] if kind=='lecture' else [],
                  'tutorials':[chapter] if kind=='tutorial' else [],'source_files':relevant,
                  'assets':[str(Path(x['path']).relative_to(folder)) for x in assets],
                  'processing':{'mode':'Source-grounded native-LaTeX authoring with frozen reviewed preferences',
                                'scope':'Week 4 only; Week 5 awaits permission','builder_sha256':sha(__file__),
                                'body_sha256':sha(body_path),'fragment_dependencies':fragment_dependencies,'preferences':preferences,'preferences_sha256':sha(ROOT/'preferences-snapshot.json'),
                                'sources_read_only':True,'raw_source_code_executed':False}}
        save(folder/'manifest.json',manifest)
        for edition in ('full','clean'):
            suffix='_FULL' if edition=='full' else ''
            tex=folder/f'Microeconomics_2_Week_4_{kind.title()}{suffix}.tex'
            render_latex(manifest,tex,source_root=folder,evidence_root=ROOT/'snapshot',include_sources=edition=='full')
            components[edition].append(tex)
    save(ROOT/'figure-assets.json',all_assets)
    cache_path=ROOT/'build-cache.json'
    cache=json.loads(cache_path.read_text()) if cache_path.exists() else {}
    compiled=[]
    toolchain=sha(PROJECT/'scripts/build-pdf.sh')+sha(PROJECT/'tools/tectonic.lock.json')
    dependencies=json.dumps({'sources':records,'assets':all_assets},sort_keys=True)
    for edition in ('full','clean'):
        suffix='_FULL' if edition=='full' else ''
        master=ROOT/f'Microeconomics_2_Week_4{suffix}.tex'
        combine_latex_notes(components[edition],master,module='Microeconomics 2',academic_year='2026--27',include_sources=edition=='full')
        for tex in components[edition]+[master]:
            content=tex.read_text().replace(r'\usepackage[hidelinks]{hyperref}',r'\usepackage[obeyspaces]{url}'+'\n'+r'\usepackage[hidelinks]{hyperref}').replace(r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',
                   r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}')
            if any(marker in content for marker in (r'\begin{Verbatim}',r'\Verb')) and r'\usepackage{fvextra}' not in content:
                content=content.replace(r'\begin{document}',r'\usepackage{fvextra}'+'\n'+r'\begin{document}')
            content=content.replace(r'\begin{document}',r'\usepackage{xurl,needspace,tikz}'+'\n'+r'\emergencystretch=3em'+'\n'+r'\setlength{\parindent}{0pt}'+'\n'+r'\begin{document}')
            content=content.replace(r'\setmainfont{DejaVu Serif}',r'\setmainfont{Liberation Serif}')
            content=content.replace('Microeconomics 2 --- Master Notes','Microeconomics 2 --- Week 4')
            raw=content.encode()
            tex.write_bytes(raw)
            key=hashlib.sha256(raw+toolchain.encode()+dependencies.encode()).hexdigest()
            pdf=tex.with_suffix('.pdf');log=tex.with_suffix('.log');old=cache.get(tex.name,{})
            reused=old.get('key')==key and pdf.exists() and log.exists() and old.get('pdf_sha256')==sha(pdf) and old.get('log_sha256')==sha(log)
            if not reused:
                result=subprocess.run(['sh',str(PROJECT/'scripts/build-pdf.sh'),str(tex)],capture_output=True,text=True,timeout=240)
                tex.with_suffix('.build-output.txt').write_text(result.stdout+'\n'+result.stderr)
                if result.returncode:raise RuntimeError(f'Compile failed: {tex}; inspect its build-output.txt')
                cache[tex.name]={'key':key,'pdf_sha256':sha(pdf),'log_sha256':sha(log)}
                save(cache_path,cache)
            with pymupdf.open(pdf) as doc:
                text='\n'.join(page.get_text() for page in doc)
                tex.with_suffix('.extracted.txt').write_text(text)
                compiled.append({'pdf':str(pdf),'pages':len(doc),'edition':edition,'compile_reused':bool(reused),
                                 'overfull_boxes':log.read_text(errors='replace').count('Overfull'),'sha256':sha(pdf)})
    assert len(compiled)==6
    # Reconcile provenance after the explicit private typography post-processing.
    for item in compiled:
        tex=Path(item['pdf']).with_suffix('.tex');sidecar=tex.with_suffix('.evidence.json')
        evidence=json.loads(sidecar.read_text());evidence['output_sha256']=sha(tex)
        for component in evidence.get('components',[]):component['sha256']=sha(component['path'])
        if tex.parent==ROOT:evidence['title']='Microeconomics 2 — Week 4'
        evidence['postprocessing']={'builder':str(Path(__file__).resolve()),'builder_sha256':sha(__file__),
                                  'citation_paragraphs':True,'wrapping_verbatim_package':'fvextra' if r'\usepackage{fvextra}' in tex.read_text() else None}
        save(sidecar,evidence)
    report={'module':'Microeconomics 2','weeks':[4],'status':'compiled-pending-final-verification','output_root':str(ROOT),
            'sources':records,'source_count':len(records),'compiled':compiled,'pdf_count':6,'pdf_pairs':3,
            'preferences_snapshot':str(ROOT/'preferences-snapshot.json'),'native_questions_and_code':True,
            'original_full_page_screenshots_appended':False,'later_weeks_started':[],
            'next_week':5,'next_week_requires_user_permission':True,'agent_token_usage':'Not instrumented'}
    save(ROOT/'generation-report.json',report)
    print(json.dumps({'status':report['status'],'artifacts':compiled},indent=2))


if __name__=='__main__':main()
