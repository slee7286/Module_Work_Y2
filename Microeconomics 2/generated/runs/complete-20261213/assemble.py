"""Publish ordered trusted components with module_knowledge's build-notes engine. Run from the repository venv."""
import hashlib,json,sys,os,re,shutil,subprocess,runpy
from pathlib import Path as P
import module_knowledge.latex as latex
from module_knowledge.authoring import build_notes
from module_knowledge.build import compile_notes
from module_knowledge.sources import check_note_input
r=P(__file__).resolve().parent
name='Microeconomics_2_Complete'
load=lambda p:json.loads(p.read_text()); dump=lambda p,j:p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
l=load(r/'sources.json')
# Manifest key, reader-facing designation, identifier, topic and source teaching date.
order=[
('models','Lecture','1','Models, equilibrium and welfare','5 October 2026'),
('power','Lectures','1–2','Market power and uniform-price monopoly','5 and 12 October'),
('pricing','Lectures','2–3','Price discrimination, tariffs and bundling','12 and 19 October'),
('ps1','Problem Set','1','Monopoly and pricing','8–22 October'),
('estimate','Lecture','3','Causal demand and supply estimation','19 October'),
('definition','Lectures','3–4','Competition economics and market definition','19 and 26 October'),
('oligopoly','Lectures','4–5','Simultaneous oligopoly: Cournot and Bertrand','26 October and 2 November'),
('ps2','Problem Set','2','Demand estimation and game theory','22 October–5 November'),
('ps3','Problem Set','3','Simultaneous games and oligopoly','29 October–12 November'),
('entry','Topic','A','Sequential games, credibility and reputation','Lectures 4–5, 26 October and 2 November'),
('ps4','Problem Set','4','Sequential games and entry','5–26 November'),
('repeated','Lecture','5','Repeated competition, collusion and policy','2 November'),
('algorithms','Topic','B','Algorithmic pricing and collusion','Lectures 5–6, 2 and 9 November'),
('l67','Lectures','6–7','Adverse selection and screening','9 and 16 November'),
('l8','Lecture','8','Signalling','23 November'),
('ps5','Problem Set','5','Adverse selection and signalling','26 November and 3 December'),
('l9','Lecture','9','Moral hazard and incentive contracts','30 November'),
('ps6','Problem Set','6','Moral hazard','3 and 10 December'),
('revision','Lecture','10','Revision: choosing the right model','7 December'),
('exam25','Exam','2025','January paper and worked answers','6 January 2025'),
('exam26','Exam','2026','January paper and worked answers','5 January 2026'),
('admin','Tutorial','3','Course arrangements','22 October 2026')]
# Course dates in the source tree. Distinguish dates of a set's release from later discussion/solutions.
expected={'ps1':[38,39,40,41,43],'ps2':[42,43,45,47,48],'ps3':[44,48,49,50],'ps4':[46,50,51,53],'ps5':[52,53,54,56],'ps6':[55,56,57,58],'l67':[24,25,26,27,28,29],'l8':[30,31,32],'l9':[33,34,35],'exam25':[1],'exam26':[2]}
known={'models':['Purpose, applications'],'ps1':['PS1 Q1','PS1 Q2','PS1 Q3','PS1 Q4'],'ps2':['PS2 DE Q1','PS2 DE Q2','PS2 DE Q3','PS2 DE Q4','Supplied voucher calculation','PS2 GT Q1','PS2 GT Q2','effort and free riding','PS2 GT Q3','location choices'],'entry':['Sequential games, complete plans','the chain-store paradox'],'oligopoly':['Oligopoly and the strategic variable','Spring water' if False else 'BP and Shell','Bertrand: price competition'],'repeated':['history, discounting and strategies','the folk-theorem lesson'],'algorithms':['Data can change how firms compete','German retail gasoline'],'admin':['Presentation format and assessment']}

def prepare(row, stage=None):
    key,label,number,title,date=row; folder=r/key
    source=(folder/'body.tex').read_text();assert not re.search(r'\\(?:input|include|write|openout|catcode|section|usepackage|documentclass)\b',source),key
    cited={}; figures=[]
    def evidence(m):
        k=m[1];assert k in l,(k,key);rec=l[k];path=rec['path'];check_note_input(P(path),r/'snapshot');cited.setdefault(k,[]).append(m[2]);return r'\sourcecite{'+path+'}{'+m[2]+'}'
    body=re.sub(r'\\sourcecite\{(s\d\d)\}\s*\{([^{}\n]+)\}',evidence,source)
    assert len(re.findall(r'\\sourcecite\{s\d\d\}',body))==0,key
    missing=[i for i in expected.get(key,[]) if f's{i:02}' not in cited];assert not missing,(key,missing)
    for path in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}',body):
        check_note_input(P(path),folder);assert (folder/path).resolve(strict=True).is_relative_to(folder);figures.append(path)
    if stage:
        # Keep each earlier publication's fragments and manifest hashes valid.
        dest=stage/key;dest.mkdir(parents=True,exist_ok=False)
        for fn in set(figures):shutil.copyfile(folder/fn,dest/fn)
        folder=dest
        # Keep the identification glossary with its final example and the capacity discussion with its recap.
        if key=='estimate':
            marker=r'\sourcecite{'+l['s40']['path']+r'}{physical p.~31}'+'\n'+r'\begin{center}\small'
            assert body.count(marker)==1
            body=body.replace(marker,marker.replace(r'\begin{center}',r'\Needspace{28\baselineskip}\begin{center}'))
        if key=='oligopoly':
            marker=r'\Needspace{8\baselineskip}\subsection{Capacity constraints and the one-shot/repeated distinction}'
            assert body.count(marker)==1
            body=body.replace(marker,marker.replace('8\\baselineskip','27\\baselineskip'))
    role=lambda x: 'transcript' if x.endswith('.txt') else x.split('/')[1].rstrip('s')
    inputs=[dict(id=k,path=l[k]['path'],sha256=l[k]['sha256'],role=role(l[k]['path'])) for k in sorted(cited)]
    sources=[dict(id=k,path=l[k]['path'],locator='; '.join(dict.fromkeys(v))) for k,v in cited.items()]
    anchors=known.get(key,[])
    if not anchors:
        # Native headings, excluding symbols and punctuation-sensitive fragments.
        headings=re.findall(r'\\subsection\{([^{}]+)\}',source)
        anchors=[m[0].strip() for s in headings if (m:=re.search(r'[A-Za-z][a-zA-Z ]{9,}',s))]
    kind='lectures' if label=='Lecture' else 'resources'
    if label=='Tutorial': label='Appendix';number='C';title='Course arrangements in Tutorial 3'
    # Numeric resources assigned to problem sets: avoid collisions between Lecture ranges and resources.
    meta={'number':number,'label':label,'date':date,'title':title,'body_file':'publish.tex','sources':sources,'reading_checks':anchors}
    if key=='models':body=r'\sourceinfo{Teaching dates are the 2026 event dates in the module folders unless a paper date is shown. Ranges on problem sets include their release and later tutorial discussions. Dates without separate confirmation are provisional.}'+'\n'+body
    (folder/'publish.tex').write_text(r'\phantomsection\label{course:'+key+r'}\par'+'\n'+body)
    data={'module':'Microeconomics 2','title':title,'academic_year':'2026--27','source_files':inputs,'assets':sorted(set(figures)),kind:[meta]}
    dump(folder/'manifest.json',data);return folder/'manifest.json',cited

def assemble(target,subset,allpdf):
    assert re.fullmatch('[a-z0-9-]+',target);out=r/target;assert not out.exists(),out
    runpy.run_path(str(r/'course-layout.py'))
    # One per-run template, explicitly recorded in sidecars. Never patch emitted TeX.
    latex._TEMPLATE=r/'template.tex'
    if not subset and target!='book-01':
        from reading_layout import navigable
        latex._TEMPLATE=navigable(latex._TEMPLATE, target)
    manifests=[];ledger={}
    for row in order:
        if subset and row[0] not in subset:continue
        path,items=prepare(row,r/('inputs-'+target));manifests.append(path)
        for k,v in items.items():ledger.setdefault(k,{})[row[0]]=v
    if not subset:assert set(l)==set(ledger),set(l)-set(ledger)
    print(target,len(manifests),'components',len(ledger),'source paths',flush=True)
    os.environ['NOTES_OFFLINE']='1'
    build_notes(manifests,r/'snapshot',out,name,pdf=allpdf)
    dump(out/'coverage.json',{k:{**l[k],'destinations':v} for k,v in sorted(ledger.items())})
    report=load(out/'build-report.json')
    if not allpdf:
        report['standalone_tex']=report['artifacts'][:-2];report['artifacts']=report['artifacts'][-2:];compile_notes(report);dump(out/'integrated-checks.json',report)
    for a in report['artifacts']:
        if a.get('issues') or P(a['tex']).stem in [name,name+'_FULL']:
            print(P(a['tex']).name,a.get('status'),a.get('pages'),a.get('issues',[])[:10]);
            if a.get('status')!='ok':print(a['log'][-850:])
    if report['status']!='checks-passed':raise SystemExit(1)
if __name__=='__main__':
    part=set(sys.argv[2:])-{'--allpdf'}
    if 'early' in part:part=set(load(r/'transfer.json')['components'])
    assemble(sys.argv[1],part,'--allpdf' in sys.argv)
