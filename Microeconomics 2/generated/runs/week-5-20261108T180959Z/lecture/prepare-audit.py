from pathlib import Path
import json,hashlib,re
O=Path(__file__).resolve().parent; R=O.parent
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec}
\setmainfont{Liberation Serif}
\usepackage{amsmath,amssymb,booktabs,multirow,graphicx,tikz,enumitem,needspace}
\usepackage[obeyspaces]{url}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlist[itemize]{topsep=3pt,itemsep=2pt,parsep=1pt}
\setlist[enumerate]{topsep=3pt,itemsep=3pt}
\setlength{\emergencystretch}{2em}
\providecommand{\lectureassetroot}{'''+str(O)+r'''}
'''
for full in [False,True]:
 name='lecture-audit'+('_FULL' if full else '')
 macro=r'\newcommand{\sourceinfo}[1]{\par\begingroup\small\color{gray}\textbf{Source audit:} #1\par\endgroup}' if full else r'\newcommand{\sourceinfo}[1]{}'
 tex=preamble+'\n\\usepackage{xcolor}\n'+macro+'\n'+r'''\begin{document}
\begin{titlepage}
\centering\vspace*{30mm}
{\LARGE Microeconomics 2\\[7mm]Week 5 lecture notes\par}
\vspace{12mm}
{\Large Repeated games, credibility and algorithmic pricing\par}
\vspace{12mm}
{\large Local '''+('full source-audit' if full else 'clean study')+r''' edition\par}
\vspace{8mm}
Native editable reconstruction and synthesis\\
Professor Tommaso Valletti's supplied materials
\vfill
Source-folder date range: 2--5 November 2026\\
Delivery dates require schedule confirmation.\\
Lecture component only; final integration owned by parent run.
\end{titlepage}
\tableofcontents
\clearpage
\input{body.tex}
\end{document}
'''
 (O/(name+'.tex')).write_text(tex)
# One row per physical source page, explicit target and disposition.
L=[('dynamic','title'),('repeated','divider'),('repeated','retained'),('repeated','retained'),('repeated','retained'),('pd','retained'),('pd','retained'),('grim','retained'),('grim','retained'),('grim','retained'),('folk','qualified'),('bertrand','question-answer'),('bertrand','retained'),('bertrand','question-answer'),('rollup','supplement'),('rollup','supplement'),('rollup','supplement'),('bertrand','divider'),('bertrand','consolidated'),('target-price','question-answer'),('repeated','consolidated'),('target-price','question-answer'),('bertrand','consolidated'),('bertrand','consolidated'),('comparative-statics','question-answer'),('target-price','qualified'),('monitoring','question-answer'),('monitoring','question-answer'),('monitoring','consolidated'),('monitoring','retained'),('monitoring','question-answer'),('monitoring','consolidated'),('monitoring','question-answer'),('recap','qualified')]
A=[('algorithms','title'),('algorithms','divider'),('algorithm-intro','retained'),('algorithm-intro','native text; decorative robot omitted'),('algorithm-intro','native storefront facts'),('off-path','consolidated'),('off-path','retained'),('off-path','question-answer'),('off-path','analogy retained; article screenshot omitted'),('calvano','native reference; paper screenshot omitted'),('off-path','retained'),('calvano','consolidated'),('calvano','retained'),('calvano','original plot'),('calvano','original plot'),('gasoline','native reference; paper screenshot omitted'),('gasoline','consolidated'),('gasoline','retained'),('gasoline','retained'),('gasoline','original plot'),('gasoline','consolidated'),('gasoline','question-answer'),('gasoline','original plot and reported estimates'),('gasoline','retained caveats'),('realpage','native hub schematic'),('realpage','retained allegations'),('realpage','original plot'),('realpage','original plot'),('algorithm-policy','consolidated'),('algorithm-policy','consolidated'),('algorithm-policy','retained'),('algorithm-policy','native axes/cases; original audit asset')]
coverage=[]
for stem,arr in [('Lecture 5',L),('Algorithmic Pricing',A)]:
 for i,(section,disp) in enumerate(arr,1): coverage.append(dict(source=stem+'.pdf',physical_page=i,target='me2-w05-l-'+section,disposition=disp,read_text=True,visual_review='source contact sheet; enlarged key embedded figures',oral_status='supplementary deck not taught in either supplied stream' if stem=='Algorithmic Pricing' else ('slide-only supplement' if i in list(range(15,19))+list(range(26,35)) else 'slides and oral explanations')))
(O/'page-coverage.json').write_text(json.dumps(coverage,indent=2))
# Nonoverlapping inclusive ranges partition complete frozen transcripts.
T1=[(1,73,'excluded','preamble/background conversation'),(74,158,'model-choice','static model bridge'),(159,310,'cost-asymmetry','cost candidates/efficiency rents'),(311,358,'cost-asymmetry','ascending auction analogy'),(359,416,'capacity','capacity and two-stage Cournot qualification'),(417,470,'capacity','one-shot procurement versus repetition'),(471,524,'sequential','equilibrium refinement'),(525,738,'entry','entry game/NE/credibility and payoff clarification'),(739,846,'entry','subgames and backward induction'),(847,988,'chain-store','reputation/advisers/20-store unravelling'),(989,1044,'sequential','break discussion, intelligible tree/subgame clarification consolidated'),(1045,1105,'excluded','fragmentary break conversation; no recoverable complete economic proposition'),(1106,1212,'reputation','optional types and capacity/inventory intuition'),(1213,1285,'reputation','prior/posterior, possible cycles, exam exclusion'),(1286,1356,'repeated','horizon/discounting/geometric series'),(1357,1387,'repeated','history-contingent markup strategy'),(1388,1493,'pd','matrix, dominance, efficiency distinction; incidental historical story not asserted'),(1494,1527,'pd','repeated stage NE'),(1528,1647,'grim','trigger, values, threshold, timing'),(1648,1667,'grim','tit-for-tat versus permanent trigger'),(1668,1775,'bertrand','airlines, N, deviation shares'),(1776,1819,'target-price','general repeated Bertrand'),(1820,1875,'comparative-statics','cost/capacity asymmetry and water case'),(1876,1951,'policy','merger effects/threshold/maverick'),(1952,2012,'policy','agreement evidence/dawn raids/damages'),(2013,2099,'excluded','closing/background conversation')]
T2=[(1,55,'excluded','background/preamble'),(56,135,'model-choice','static models/capacity bridge'),(136,203,'model-choice','airline route/slot/fleet-specific model choice'),(204,221,'model-choice','paradox assumptions'),(222,391,'cost-asymmetry','asymmetric costs/candidates/no fixed costs'),(392,457,'capacity','capacity example and Cournot equivalence qualification'),(458,515,'capacity','procurement versus repeated markets'),(516,581,'sequential','threats and refinement'),(582,777,'entry','entry game and NE candidate'),(778,885,'entry','subgames/backward induction'),(886,903,'excluded','break/transition'),(904,943,'chain-store','reputation/financial advisers'),(944,1109,'chain-store','20-store game/unravelling'),(1110,1185,'reputation','types/commitment/excess capacity/inventory'),(1186,1261,'reputation','beliefs and conditional entry cycles'),(1262,1341,'repeated','infinite horizon/discounting/NPV'),(1342,1489,'pd','dilemma/dominance/efficiency; incidental biography consolidated'),(1490,1539,'grim','repeated NE and trigger definition'),(1540,1613,'grim','values, timing, threshold; transcription error recorded'),(1614,1709,'bertrand','airlines/symmetric N incentive logic'),(1710,1773,'policy','law/communication/damages and jurisdiction caveat'),(1774,1839,'policy','critical thresholds/unilateral/coordinated effects'),(1840,1859,'policy','maverick removal'),(1860,1903,'comparative-statics','Nestle/Perrier capacity example'),(1904,1939,'excluded','closing and fragmentary conversation')]
trans=[]
for stream,rows in [(1,T1),(2,T2)]:
 for a,b,target,reason in rows: trans.append(dict(source=f'lecture_transcript_{stream}.txt',start_line=a,end_line=b,target=None if target=='excluded' else 'me2-w05-l-'+target,disposition='excluded nonteaching/unintelligible' if target=='excluded' else 'retained or consolidated',content=reason,read_complete=True))
(O/'transcript-coverage.json').write_text(json.dumps(trans,indent=2))
body=(O/'body.tex').read_text()
qids=re.findall(r'\\label\{(me2-w05-q-[^}]+)\}',body)
(O/'question-ledger.json').write_text(json.dumps([dict(id=q,order=i+1,answer='immediately following labelled paragraph',scope='lecture slide/oral prompt; not a Tutorial 5 problem',wording='oral prompts consolidated as a complete reconstruction; slide case prompts preserved',authority='supplied slide/lecturer with independently labelled corrections or supplement where explicit') for i,q in enumerate(qids)],indent=2))
errors=[
('pd-boundary','Lecture 5 pp9,11','V C > V D iff beta > 0.25','Strict preference is correct; equilibrium also includes beta=1/4; clean keeps weak boundary.'),
('folk-scope','Lecture 5 p11','grim trigger can sustain any profile of actions','Add feasibility, individual rationality and theorem-specific monitoring/punishments. Not every action profile qualifies.'),
('finite-scope','Lecture 5 p34','No co-operation in finitely repeated games','Restrict backward unravelling to known finite horizon/unique stage equilibrium under relevant complete-information assumptions.'),
('target-deviation','Lecture 5 pp22,26','Any price above marginal cost; V D=N pi*','Use actual best deviation; targets above monopoly price may have a larger deviation profit.'),
('cost-ties','T1 218--302; T2 342--370','11.99 versus 12 or price 12 with all sales to efficient firm','Exactness depends on price grid, tie allocation and profit shape. Preserve limiting price intuition with qualification.'),
('capacity-generality','T1 376--414; T2 398--454','only equilibrium is monopoly price; two-stage outcome exactly Cournot','Undercutting check alone omits upward deviations/rationing; equivalence needs additional assumptions.'),
('pd-transcript-number','T2 1580','one fourth 0.35','Use 1/4=0.25, independently recomputed.'),
('water-case-conflict','T1 1844; T2 1864','Perrier/Evian versus Nestle/Perrier','Keep capacity mechanism; do not silently validate conflicting historical identity.'),
('threshold-slip','T1 1916','more possibility of competition','Context and T2 1804 imply collusion when critical threshold moves left.'),
('legal-shorthand','T1 1952--2008; T2 1716--1772','UK/Europe Article101; no communication evidence no case; Europe no jail','EU Article101 not UK law label; communication can be indirect; sanctions jurisdiction-specific. Preserve pedagogical distinction, not universal legal rule.'),
('unit-difference','T1 1418--1426; T2 1378--1392','years versus months in prison analogy','Use abstract utility penalties matching matrix, no false unit precision.'),
('algorithm-unrecorded','Both transcripts defer algorithms; full AP deck supplied','Algorithmic pricing next lecture','Retain deck as explicit supplementary supplied material, not oral Week5 teaching.'),
('date-provisional','folder2026-11-02_05','No separate schedule in frozen scope','Display folder range, mark provisional; parent must confirm schedule before final sign-off.')]
(O/'source-errors.json').write_text(json.dumps([dict(id=a,locator=b,original=c,disposition=d) for a,b,c,d in errors],indent=2))
(O/'cross-week-ledger.json').write_text(json.dumps({'stable_prefix':'me2-w05','links':[{'from':'me2-w05-l-model-choice','topic':'previous-week Cournot/Bertrand','action':'short prerequisite bridge only; no external label required'},{'from':'me2-w05-l-algorithms','topic':'next lecture algorithmic pricing','action':'supplementary supplied deck retained once; eventual semantic master should deduplicate taught version without losing this provenance'}],'integration':'Do not renumber IDs when combining five weeks. Parent owns cross-week deduplication and final PDFs. No Tutorial5 available or invented.'},indent=2))
(O/'assembly-ledger.json').write_text(json.dumps({'body':'body.tex','type':'native editable synthesis/reconstruction, not recovered source TeX','asset_root_macro':'lectureassetroot','required_packages':['geometry (24mm)','fontspec (Liberation Serif)','amsmath','amssymb','booktabs','multirow','graphicx','tikz','enumitem','needspace','url[obeyspaces] BEFORE hyperref','hyperref','xcolor (full wrapper only)'],'indent':'0pt','sourceinfo':'typed optional provenance, stripped only by macro in clean; mathematical corrections and answer authority outside macro','native_tables':['entry payoff matrix','chain-store payoff table','original-orientation PD matrix'],'native_figures':['entry game tree','hub-and-spoke conceptual schematic'],'embedded_study_plots':['ap-14','ap-15','ap-20','ap-23','ap-27','ap-28'],'supplement_labels':['optional reputation formal details','Bayesian formula independent','general stationary/growth thresholds independent','standard Q-learning update independent','IV assumptions independent','algorithmic deck not orally taught'],'no_teaching_code_execution':True,'no_external_models':True,'parent_final_integration':True},indent=2))
print('pages',len(coverage),'transcript ranges',len(trans),'questions',len(qids),'labels',len(re.findall(r'\\label\{',body)))
