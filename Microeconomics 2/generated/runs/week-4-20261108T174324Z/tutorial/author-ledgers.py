from pathlib import Path
import json,hashlib
T=Path(__file__).resolve().parent; R=T.parent
S='source/tutorials/2026-10-29_04/Tutorial 4 - slides.pdf'
ids=['PS2-DE-Q2','PS2-DE-Q3','PS2-DE-Q4','PS2-GT-Q1','PS3-Q1','PS3-Q2','PS3-Q3']
titles=['Demand estimation: endogenous price and quantity','Demand estimation: consultant pricing advice','Supply elasticity across wheat markets','Game theory: restaurant coordination','Simultaneous moves: steroid incentives','Cournot: spring-water duopoly','Bertrand: price competition and entry']
parts=[[''],[''],list('abcdef'),list('abcd'),list('abcd'),list('abc'),list('abcd')]
locs=[[4,5],[16,17,18],list(range(19,32)),list(range(33,40)),[1],[1],[2]]
body=[r'% Native editable reconstruction, not recovered original TeX. Resolve tutorial/... from run root.',r'\subsection{Tutorial 4: identification and simultaneous games --- 29 October 2026 (provisional)}',r'\label{tutorial:week4}',r'\sourceinfo{The event-folder date is 29 October 2026; the tutorial cover states October 2026 only, so the day is provisional. PS3 is headed November 2026, despite being staged in this tutorial folder. The tutorial actually teaches PS2 Demand Estimation Q2--Q4 and Game Theory Q1; PS3 Q1--Q3 are separately supplied practice, not inferred Tutorial 4 solutions. All 44 current source pages were read. No Week 5 source was accessed.}',r'\sourcecite{'+S+r'}{physical pp.~1--3: Microeconomics 2, Tutorial 4, Melik Koca, October 2026; outline}',r'\subsubsection{Notation and answer authority}',r'\begin{itemize}',r'\item $p>0$ is price, $y\geq0$ is output, $c(y)$ is cost, and $c\prime(y)$ is marginal cost. Demand elasticity $\delta=-\partial\log D/\partial\log p>0$ is a magnitude; supply elasticity is $\sigma=\partial\log S/\partial\log p$. $\mu=p/MC$ is a factor, not the percentage markup $\mu-1$ or the Lerner index $(p-MC)/p$.',r'\item \textbf{Supplied tutorial-written answer} identifies an answer explicitly present in the supplied tutorial slides. \textbf{Independent practice answer/check --- nonofficial} identifies newly worked reasoning, not an official answer key. These authorities remain distinct even when their results coincide.',r'\end{itemize}']
# use standard prime, no bespoke notation macros
body=[x.replace(r'c\prime(y)',r"c'(y)") for x in body]
questions=[]; pairs=[]
for i,(id,title,ps,loc) in enumerate(zip(ids,titles,parts,locs)):
    supplied=i<4
    body += [r'\clearpage',r'\subsubsection{'+id.replace('-',' ')+' : '+title+'}',r'\label{q:W4-'+id+'}',r'\noindent\begin{minipage}{\linewidth}',r'\textbf{Complete original question.}\par',r'\input{tutorial/question-'+id+'.tex}']
    if supplied:
        cite='prior PS2 question fragment, corroborated by current tutorial physical pp.~'+str(loc[0])+'--'+str(loc[-1])
        body += [r'\sourcecite{source/tutorials/2026-10-22_03/PS2-1.pdf}{'+cite+r'; read-only prior frozen dependency}']
    else:
        body += [r'\sourcecite{source/tutorials/2026-10-29_04/PS3.pdf}{physical p.~'+str(loc[0])+', '+id.replace('-',' ')+r'}']
    body += [r'\end{minipage}']
    if not supplied:
        body += [r'\paragraph{Independent practice answer --- nonofficial.}\mbox{}\par',r'\label{ans:W4-'+id+'}',r'\sourceinfo{No official standalone PS3 solution file or explicit PS3 answer appears in the supplied Tutorial 4 slides. The independent answer does not close that official-answer source gap.}']
    body += [r'\input{tutorial/answer-'+id+'.tex}']
    if supplied:
        body += [r'\sourceinfo{Stable cross-week question ID '+id+r': Week 3 contains an independent answer to the same original question. A future mega-document must keep the question once, then retain Week 3 independent and Week 4 supplied tutorial-written authorities separately, including their qualifications; do not relabel the earlier answer as supplied.}']
    q={'id':id,'units':[id+p for p in ps],'question':f'tutorial/question-{id}.tex','answer':f'tutorial/answer-{id}.tex','authority':'supplied tutorial-written + separately labelled independent checks' if supplied else 'independent practice answer only; no supplied PS3 answer','source_pages':loc,'source':S if supplied else 'source/tutorials/2026-10-29_04/PS3.pdf','prior_week_same_question':3 if supplied else None,'options':0,'complete_original':True}
    questions.append(q); pairs.append({**q,'question_occurrence_label':'q:W4-'+id,'answer_occurrence_label':'ans:W4-'+id,'order':'complete question, then supplied answer if present, then independent checks; PS3 independent answer immediately follows question'})
body += [r'\subsubsection{Tutorial recap}',r'\begin{itemize}',r'\item Causal elasticities need identified curve shifts and a correctly oriented regression; the same logic applies to demand and supply.',r'\item Dominant strategies and Nash equilibrium are about unilateral incentives, not joint welfare. Coordination mixing must make the other player indifferent.',r'\item Quantity competition and price competition are different games. Cost curvature, tie-breaking and equilibrium selection materially change price competition.',r'\end{itemize}',r'\sourceinfo{Administrative source material: p.~40 asks ``Questions?''; p.~41 announces the next tutorial: Problem set 2, 2. Game theory (2), (3), and Problem set 3, 1. Simultaneous Move Games and Oligopoly (1). This is a future agenda, not a present answer authority. P.~42 says ``See you next week!''. No later tutorial was opened.}']
(T/'body.tex').write_text('\n'.join(body)+'\n')
(T/'question-ledger.json').write_text(json.dumps({'questions':questions,'question_groups':7,'question_units':sum(map(len,parts)),'PS3_question_groups':3,'PS3_subparts':11,'prior_repeated_groups':4,'zero_poll_options':True},indent=2))
(T/'practice-pairing.json').write_text(json.dumps({'pairs':pairs,'counts':{'groups':7,'units':23,'supplied_tutorial_groups':4,'independent_only_groups':3},'authority_note':'Matrix supports PS2-GT-Q1a; explicit best-response reasoning for b is independently expanded. Explicit c,d answers are supplied.'},indent=2))
coverage=[]
for p in range(1,43):
    if p<=3: target='body.tex opening'; role='title/outline/section divider, full-only administrative coverage'
    elif p<=14: target='answer-PS2-DE-Q2.tex'; role='question/answer/recap, repeats consolidated with all unique formulas and original plots'
    elif p==15: target='body.tex PS2-DE-Q3 heading'; role='section divider'
    elif p<=18: target='question-PS2-DE-Q3.tex + answer-PS2-DE-Q3.tex'; role='repeated full question and supplied answer, consolidated'
    elif p<=31: target='question-PS2-DE-Q4.tex + answer-PS2-DE-Q4.tex'; role='complete six-part question and all supplied answers; diagram repeats consolidated'
    elif p==32: target='body.tex PS2-GT-Q1 heading'; role='section divider'
    elif p<=39: target='question-PS2-GT-Q1.tex + answer-PS2-GT-Q1.tex'; role='complete question and supplied matrix/pure/mixed answers; repeat matrices consolidated'
    else: target='body.tex closing sourceinfo'; role='full-only administrative material'
    coverage.append({'source':S,'physical_page':p,'read_text':True,'visually_inspected':True,'target':'tutorial/'+target,'disposition':role})
for p in [1,2]: coverage.append({'source':'source/tutorials/2026-10-29_04/PS3.pdf','physical_page':p,'read_text':True,'visually_inspected':True,'target':'tutorial/question-PS3-Q1.tex + question-PS3-Q2.tex' if p==1 else 'tutorial/question-PS3-Q3.tex','disposition':'native complete original questions with adjacent independently worked answers'})
(T/'coverage.json').write_text(json.dumps({'source_pages':44,'covered_pages':44,'unread_pages':0,'pages':coverage},indent=2))
assembly={'component':'tutorial/body.tex','date':'2026-10-29','date_authority':'event folder only, provisional day; source states October 2026','packages':['amsmath','amssymb','graphicx','array','booktabs','needspace','url (obeyspaces)','xurl','fontspec','upquote','hyperref','tikz'],'fonts':['Liberation Serif (regular/bold/italic/bold italic)','Nimbus Sans'],'wrapper_requirements':['parindent=0, 24mm margins, 11pt','define sourcecite with 2 args and sourceinfo with 1 arg; both no-op in clean edition','Unicode fontspec; url obeyspaces loaded before hyperref','resolve tutorial/... from the Week 4 run root or add run root to input@path/graphicspath','parent owns top-level sections, contents page and final six-PDF builds'], 'stable_ids':{q['id']:q['units'] for q in questions},'mega_assembly':{'deduplicate_question_blocks':True,'repeated_from_week3':ids[:4],'new_PS3':ids[4:],'rule':'For each stable question ID retain one complete original question, immediately followed by all distinct answer authorities. Week3 independent reasoning remains nonofficial; append Week4 tutorial-written answer separately with Week4 independent checks. Do not discard qualifiers, silently reconcile conflicts, duplicate original questions, or upgrade an independent answer to official. Prefix TeX labels by occurrence/week, not stable ledger IDs.','future_PS3':'Match exact stable PS3-Q1a--d, PS3-Q2a--c, PS3-Q3a--d. A later supplied answer, if authorised, must supplement rather than overwrite this independent authority. No future source dependency has been opened.'},'counts':{'source_pages':44,'question_groups':7,'question_units':23,'original_source_figures':5,'independent_requested_answer_graph':1}}
(T/'assembly-ledger.json').write_text(json.dumps(assembly,indent=2))
print('body + coverage + pairing + question + assembly ledgers authored; 44 pages, 7 groups, 23 units')
