"""Build and verify both final Mock 1 editions from frozen native content."""
from pathlib import Path
import json,hashlib,re,subprocess
import pymupdf
from module_knowledge.latex import render_latex
R=Path(__file__).resolve().parent
P=Path('/home/siheon/projects/module-knowledge')
M=R.parents[2]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
records=json.loads((R/'source-manifest.json').read_text())
assert all(sha(M/x['path'])==sha(R/'snapshot'/x['path'])==x['sha256'] for x in records)
assert sha(P/'config/note-preferences.json')==sha(R/'authoring-contract/note-preferences.json')
body=(R/'authoring/body.tex').read_text()
body=re.sub(r'\\section\{Mock Midterm 1:[^{}]+\}\s*','',body,count=1)
(R/'authoring/assembled-body.tex').write_text(body)
manifest={'module':'Machine Learning','title':'Machine Learning — Mock 1','academic_year':'2025/2026','lectures':[{'number':1,'date':'Teaching date not supplied','title':'Mock Midterm 1: supervised learning, optimisation and simulation','body_file':'assembled-body.tex','sources':[{'path':x['path'],'locator':f"physical PDF pp.1--{x['pages']}"} for x in records]}],'tutorials':[],'processing':{'raw_source_code_executed':False,'body_sha256':sha(R/'authoring/body.tex')}}
checks=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
artifacts=[]
code=json.loads((R/'authoring/source-code.json').read_text())['blocks']
pairs=json.loads((R/'authoring/practice-pairing.json').read_text())['pairs']
for edition in ['full','clean']:
    tex=R/('Machine_Learning_Mock_1'+('_FULL' if edition=='full' else '')+'.tex')
    render_latex(manifest,tex,source_root=R/'authoring',evidence_root=R/'snapshot',include_sources=edition=='full')
    s=tex.read_text().replace('Lecture 1:','Mock 1:')
    s=s.replace(r'\begin{document}',r'\usepackage{fvextra,xurl,needspace}'+'\n'+r'\emergencystretch=3em'+'\n'+r'\setlength{\parindent}{0pt}'+'\n'+r'\begin{document}')
    s=s.replace(r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}')
    tex.write_text(s)
    p=subprocess.run(['sh',str(P/'scripts/build-pdf.sh'),str(tex)],capture_output=True,text=True,timeout=240)
    tex.with_suffix('.build-output.txt').write_text(p.stdout+p.stderr)
    assert p.returncode==0,p.stderr
    pdf=tex.with_suffix('.pdf');log=tex.with_suffix('.log').read_text(errors='replace')
    evidence=tex.with_suffix('.evidence.json');d=json.loads(evidence.read_text());d['output_sha256']=sha(tex);evidence.write_text(json.dumps(d,indent=2)+'\n')
    with pymupdf.open(pdf) as doc:
        pages=[p.get_text() for p in doc];text='\n'.join(pages)
        compact=lambda t:re.sub(r'\s+','',t)
        mono=compact(''.join(s['text'] for p in doc for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if 'Mono' in s['font']))
        check(edition+' navigation',bool(doc.get_toc()) and 'Contents' in pages[1])
        check(edition+' no overflow','Overfull' not in log)
        check(edition+' no missing glyphs','Missing character:' not in log and '\ufffd' not in text)
        check(edition+' no page screenshots',all(not p.get_images() for p in doc))
        check(edition+' provenance',('source/exams/' in text)==(edition=='full'))
        for b in code:
            check(edition+' native code '+b['id'],b['canonical_text'].strip() in s)
            check(edition+' printable code '+b['id'],compact(b['canonical_text']) in mono)
        maps={}
        for pair in pairs:
            label=pair['id'].replace('mock1-p','Problem ')+':'
            hits=[i+1 for i,t in enumerate(pages) if label in t]
            check(edition+' question present '+pair['id'],bool(hits))
            maps[pair['id']]=hits
        artifacts.append({'pdf':str(pdf),'pages':len(doc),'edition':edition,'sha256':sha(pdf),'question_physical_pages':maps})
failed=[x for x in checks if not x['passed']]
report={'status':'passed' if not failed else 'failed','check_count':len(checks),'failures':failed,'checks':checks,'artifacts':artifacts,'sources':records,'body_sha256':sha(R/'authoring/body.tex'),'visual_review':'pending'}
(R/'final-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['checks','sources']},indent=2))
assert not failed
