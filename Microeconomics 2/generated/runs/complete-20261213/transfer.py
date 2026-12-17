"""Rebase the verified first-half book onto the new frozen course; insert the PS2 key and Tutorial 5."""
from pathlib import Path as P
import hashlib,json,re,shutil,math,itertools
import pymupdf as fitz
r=P(__file__).resolve().parent
m=r.parents[2]; b=r.parent/'mega-weeks-1-5-20261108T183353Z'
load=lambda p:json.loads(p.read_text()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
l=load(r/'sources.json'); ref={s['path']:k for k,s in l.items()}
for k,v in l.items():
    p=P(v['path']);assert not p.is_absolute() and '..' not in p.parts and not {'project','projects'}.intersection(x.casefold() for x in p.parts[:-1]); assert sha(m/p)==sha(r/'snapshot'/p)==v['sha256']
old=load(b/'source-agreement.json');assert all(s['sha256']==l[ref[s['path']]]['sha256'] for s in old)
hh={x['path']:x['sha256'] for k in ['dependency','artifact'] for x in load(b/f'{k}-hashes.json')}
assert sha(b/'body.tex')==hh[str(b/'body.tex')]=='81cb5ee96464acba1400e805c41d7b612d5e62c42c37b223cba5b4fa561e756b'
t=['']+(b/'body.tex').read_text().splitlines()
figs={};moved={}
def img(match):
    if match[1]=='ps2-beach.pdf': return match[0] # new vector crop below, not an inherited asset
    p=P(match[1]); assert p.resolve().is_relative_to(r.parent) and not {'project','projects'}.intersection(x.casefold() for x in p.relative_to(m).parts)
    key=sha(p);assert key==hh[str(p)]; dest=folder/('w'+key[:22]+p.suffix)
    if not dest.exists():shutil.copyfile(p,dest)
    assert sha(dest)==key;figs[str(p)]={'sha256':key,'new':str(dest.relative_to(r))};return match[0].replace(str(p),dest.name)
def cite(s,loc):return r'\sourcecite{'+s+'}{'+loc+'}'
# Stable IDs retained, replacing version-specific build commentary with this edition's evidence.
for i,loc in [(1348,'1'),(1645,'1--2'),(1805,'2'),(1868,'2')]:t[i]=cite('s38','pp. '+loc)
for i,loc in [(2759,'1'),(2789,'1'),(2936,'1'),(2997,'1--2'),(3695,'2--3'),(3775,'3'),(3823,'3--4')]:t[i]=cite('s42','pp. '+loc)
for i,loc in [(2764,'1--2'),(2822,'2'),(2956,'2--3'),(3047,'3--5'),(3722,'5--7')]:
    t[i]=re.sub(r'\\paragraph\{.*?\}',lambda z:r'\paragraph{Supplied solution and tutorial explanation.}',t[i])
    t[i-1]=cite('s47','pp. '+loc)
for i in (2794,2941,3002,3700):t[i]=t[i].replace('Independent practice answer --- nonofficial; supplied official answer unavailable.', 'Independent derivation and interpretation.')
# Connect the two authorities, consolidate where they agree; keep qualifications, including inverse regression, in study edition.
for i in [2924,2973,3101,3753]:t[i]=''
for i,s in enumerate(t):
    if 'future mega-document' in s and s.startswith(r'\sourceinfo'):t[i]=''
    if i in [2761,2791,2938,2999,3697,3777,3825] and 'Week 3 / Tutorial 3' in s:t[i]=''
    if i in [2817,2951,3042,3717] and 'Week 4 / Tutorial 4' in s:t[i]=''
    t[i]=t[i].replace(r'\mbox{}\par\mbox{}\par',r'\mbox{}\par')
t[1329]='The worked answers distinguish the solution sheet, tutorial explanations and independent checks. Where the numbers in the question and the solution differ, follow both calculations before choosing the appropriate assumption.'
t[2777]=t[2777].split(' Pages with blank')[0]
t[3083]=r'''\Needspace{8\baselineskip}\paragraph{Supplied voucher calculation.}
Suppose the average price received by growers rises by $2\%$ while equilibrium sales rise by $10\%$. The percentage-change estimate for supply is $10/2=5$. Consumers pay approximately $10\%-2\%=8\%$ less. The implied magnitude of the demand elasticity is therefore $10/8=1.25$, assuming symmetric responses and no direct effect of the voucher beyond its price reduction.
\sourcecite{s47}{p. 5, part (f)}

\textbf{Independent check: which prices enter?} A farmer who previously received 100 now receives 102. The shopper pays $0.9\times102=91.8$, a fall of $8.2\%$, not exactly $8\%$. Keeping finite percentage changes gives $10/8.2\simeq1.220$. For constant elasticities the exact log changes give
\[
 \sigma=\frac{\log(1.10)}{\log(1.02)}\simeq4.813,\qquad
 \delta=-\frac{\log(1.10)}{\log(0.918)}\simeq1.114.
\]
The distinction is between a first-order approximation and an exact finite move, not two different experiments.'''
t[3780]=t[3780].replace('Independent practice answer --- nonofficial; supplied official answer unavailable.','Supplied solution and Tutorial 5: effort and free riding.')
t[3781]=t[3781].replace('Payoffs are','You choose the row; your classmate chooses the column. Payoffs are')
t[3796]=cite('s47','pp. 7--9')+cite('s48','pp. 3--14')
t[3797]=t[3797].replace('This is \\emph{not}',r'\textbf{Independent qualification.} This is \emph{not}')
t[3828]=t[3828].replace('Independent practice answer --- nonofficial; supplied official answer unavailable.','Supplied solution and Tutorial 5: location choices.')+r'''
\noindent\begin{minipage}{\linewidth}\centering
\includegraphics[width=.49\linewidth]{ps2-beach.pdf}\par
\small\raggedright The blue schedule gives your location $y$ for each rival location $x$. The red schedule reverses the roles. The marked centre is the common best response. Only the eleven integer positions are feasible.\end{minipage}\par
\sourcecite{s47}{pp. 9--12; graph p. 11}\sourcecite{s48}{pp. 15--26}

If the rival is at 3, moving to 4 attracts all eight consumers to its right. If it is at 6, matching it splits eleven sales in expectation and moving either way secures only five at best.

\textbf{Independent calculation on the integer grid.} Here $i$ is your own position and $j$ your rival's; the discrete diagram below puts $i$ on the horizontal axis.\par'''
t[3923]=r'''\textbf{(d) Supplied welfare argument.} Moving one stand from 6 to 7 leaves consumers 1--6 just as close to a stand while strictly reducing the walks of consumers 7--11. This is already enough to reject efficiency. For a continuous uniform beach the two halves are each served at their median: the quarter and three-quarter points. A seller cares about the marginal customer whose choice can be changed, not every customer's walk.

\textbf{Independent finite-grid check.} With equally spaced point consumers, minimise total walking distance, or maximise its negative:'''
t[3932]+=r''' The familiar complaint about lack of choice between the main UK or US parties fits the model; rising polarisation does not.'''
t[3934]+=r''' For example, positioning cereals on a sweetness--health spectrum can leave both ends poorly served even though neither producer wants to move.'''
t[3180]='A useful market definition depends on how buyers respond when the relative attractiveness of products changes. The examples below distinguish observed switching from hypothetical survey answers.'
t[4587]=r'''\textbf{When does fast price adjustment sustain high prices?} Distinguish mechanical reactions to a rival, learned retaliation and coordination through a shared supplier. Similar price patterns can arise from very different incentives.'''
t[4589]='';t[4590]=cite('s20','pp. 1--32; written examples and figures')
t[4733]=cite('s21','p. 34, recap')
# Legacy week 4/5 provenance was expressed as prose notes, with names abbreviated. Expand to real hashed paths as well.
for no,links in {3304:{'s18':'lines 82--848, 1030--1246','s19':'lines 44--810'},3337:{'s15':'pp. 1--47','s18':'lines 850--1028 and 1248--2138','s19':'lines 886--1924'},3381:{'s16':'pp. 1--3'},3629:{'s22':'lines 74--470','s23':'lines 56--514'},4178:{'s15':'pp. 48--81','s22':'lines 472--1284','s23':'lines 516--1260'},4277:{'s17':'pp. 1--4'},4384:{'s21':'pp. 1--34','s22':'lines 1286--2012','s23':'lines 1262--1902'}}.items():
    t[no]+='\n'+''.join(cite(k,v) for k,v in links.items())
# Keep the actual tutorial information (not files from a project directory) outside the study sequence.
t[4739]=r'\subsection{Presentation format and assessment}'
chapters={'models':[(4,376)],'power':[(380,948)],'pricing':[(952,1324)],'ps1':[(1328,1953)],'estimate':[(1957,2735)],'definition':[(3107,3319)],'oligopoly':[(3323,3673)],'ps2':[(2739,3101),(3677,3938)],'entry':[(4178,4356)],'repeated':[(4360,4582)],'algorithms':[(4586,4734)],'admin':[(4738,4770)]}
for chapter,ranges in chapters.items():
    folder=r/chapter;folder.mkdir(exist_ok=True)
    body='\n\\clearpage\n'.join('\n'.join(t[a:z+1]).strip() for a,z in ranges)
    body=re.sub(r'\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}',img,body)
    for path,key in ref.items():body=body.replace(r'\sourcecite{'+path+'}',r'\sourcecite{'+key+'}')
    if chapter=='ps2':
        doc=fitz.open(r/'snapshot'/l['s47']['path']); d=fitz.open();clip=fitz.Rect(222,90,440,298);page=d.new_page(width=clip.width,height=clip.height);page.show_pdf_page(page.rect,doc,10,clip=clip);d.save(folder/'ps2-beach.pdf',garbage=4,deflate=True,no_new_id=True)
        body=r'''\textbf{Part I: Demand estimation.} Questions 1--4 distinguish a causal curve from the relationship between observed equilibria. Part II applies best responses to coordination, free riding and location.\par
''' +body.replace('\\clearpage\n\\par\\noindent\\par\\noindent\\begin{minipage}{\\linewidth}\n\\Needspace{8\\baselineskip}\\subsection{PS2 GT Q1',r'''\clearpage
\textbf{Part II: Game theory.}\par
\par\noindent\begin{minipage}{\linewidth}
\Needspace{8\baselineskip}\subsection{PS2 GT Q1''')
    assert '/home/' not in body and r'\iffullnote' not in body
    (folder/'body.tex').write_text(body+'\n'); moved[chapter]={'origin_lines':ranges,'keys':sorted(set(re.findall(r'\\sourcecite\{([^}]+)',body)))}
print('migrated',len(figs),'figures;',len(moved),'components');print('old sources not cited',set(ref[v['path']] for v in old)-set(k for j in moved.values() for k in j['keys']))
(r/'transfer.json').write_text(json.dumps({'previous':str(b),'verified_sources':sorted(set(ref[v['path']] for v in old)),'components':moved,'assets':figs,'ps2_graph':{'source':'s47','page':11,'clip':list(clip),'sha256':sha(r/'ps2/ps2-beach.pdf')},'replaced':{'3940--4174':'PS3 rewritten using s44 s48 s49 s50','4773--end':'obsolete source availability notes omitted'}},indent=2))
