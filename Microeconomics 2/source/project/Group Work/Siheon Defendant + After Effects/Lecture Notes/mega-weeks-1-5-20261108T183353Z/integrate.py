from pathlib import Path
import json,re,hashlib,datetime,subprocess
ROOT=Path(__file__).resolve().parent
MODULE=ROOT.parents[2]
PROJECT=Path('/home/siheon/projects/module-knowledge')
C=json.loads((MODULE/'generated/week-1-to-5-campaign.json').read_text())
RUNS={int(k):Path(v['run']) for k,v in C['weeks'].items()}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(n,d):(ROOT/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
deps={}; ranges=[]; chunks=[]; questions=[]; dispositions=[]
def dep(p,role):
 p=p.resolve();assert p.is_file(),p
 deps[str(p)]={'path':str(p),'sha256':sha(p),'role':role}
 return p
for p in [MODULE/'generated/week-1-to-5-campaign.json',PROJECT/'AGENTS.md',PROJECT/'docs/feedback-learning.md',PROJECT/'docs/note-review-guide.md',PROJECT/'config/note-preferences.json',Path('/home/siheon/projects/OneDrive/note-feedback/edits.json'),PROJECT/'scripts/build-pdf.sh']:dep(p,'contract/toolchain')
for w,r in RUNS.items():
 for role in ['lecture','tutorial']:
  for n in ['assembly-ledger.json','cross-week-ledger.json','question-ledger.json','practice-pairing.json','source-errors.json','review-gaps.json']:
   p=r/role/n
   if p.exists():dep(p,'reviewed integration ledger')
 for n in ['source-manifest.json','final-verification.json']:
  dep(r/n,'reviewed source/verification')

def expand(s,w,role):
 base=RUNS[w]
 s=s.replace('\\lectureassetroot',str(base/'lecture'))
 def inc(m):
  token=m.group(1);p=Path(token)
  if not p.is_absolute():p=base/token
  if not p.suffix:p=p.with_suffix('.tex')
  dep(p,'transcluded native text/figure');return '\n'+expand(p.read_text(),w,role).strip()+'\n'
 s=re.sub(r'\\input\{([^{}]+)\}',inc,s)
 def graphic(m):
  p=Path(m.group(2));p=p if p.is_absolute() else base/p
  dep(p,'original artwork or reviewed diagram asset')
  return '\\includegraphics'+(m.group(1) or '')+'{'+str(p)+'}'
 s=re.sub(r'\\includegraphics(\[[^\]]*\])?\{([^{}]+)\}',graphic,s)
 s=re.sub(r'\\sourcecite\{\\(?:nolinkurl|detokenize)\{([^{}]+)\}\}',lambda m:'\\sourcecite{'+m.group(1)+'}',s)
 s=re.sub(r'\\label\{([^}]+)\}',lambda m:'\\label{W'+str(w)+'-'+role+'-'+m.group(1)+'}',s)
 return s

def take(w,role,a,b=None,name=None):
 p=dep(RUNS[w]/role/'body.tex','reviewed native body');lines=p.read_text().splitlines(True);b=b or len(lines)+1
 s=''.join(lines[a-1:b-1]);ranges.append({'week':w,'role':role,'path':str(p),'lines':[a,b-1],'sha256':hashlib.sha256(s.encode()).hexdigest(),'destination':name or 'topic integration','disposition':'reused native fragment'})
 s=re.sub(r'^\\(?:begin|end)group\s*$', '', s, flags=re.M)
 return expand(s,w,role)
def section(title,dates):
 chunks.append('\\clearpage\n\\section{'+title+'}\n\\textit{'+dates+'}\n')
def add(s):chunks.append(s)
def note(s):return '\\sourceinfo{'+s+'}\n'
def wrapitems(s):return '\\begin{itemize}\n'+s+'\\end{itemize}\n'
def merged(w,role,a,b,target,why):
 dispositions.append({'week':w,'role':role,'lines':[a,b-1],'target':target,'disposition':'semantic consolidation','reason':why})

section('Foundations: models, equilibrium and welfare','Lecture 1 --- 5 October 2026 (provisional)')
add(take(1,'lecture',1,372,'Foundations'))
section('Market power and uniform-price monopoly','Lectures 1--2 --- 5 and 12 October 2026 (provisional)')
add(take(1,'lecture',372,None,'Monopoly foundations'))
add(note('Repeated introductory definitions, marginal-revenue and area-accounting arguments from Lecture 2 are consolidated with Lecture 1 above.'))
add('\\textbf{Additional applications and sufficient conditions.} Russian vodka exclusivity is another historical legal-protection illustration. Search, social media, transport and communications also illustrate scale effects. For twice-differentiable inverse demand and cost, $2P_D\'(y)+yP_D\'\'(y)-c\'\'(y)<0$ throughout the interior gives strict concavity of monopoly profit; first-order equality alone is not sufficient.\n')
# Preserve the unique domain/optimisation statement; other introductory formulae already occur in W1.
add(wrapitems(take(2,'lecture',11,16,'General feasible domain')))
add('\\subsubsection{Reading the monopoly diagram}\n'+take(2,'lecture',31,36,'Monopoly diagram'))
merged(2,'lecture',3,59,'W1 monopoly foundations','Same definitions, product-rule correction, linear-demand MR, optimum and surplus decomposition; general domain and new historical example retained explicitly.')
add(take(2,'lecture',59,269,'Monopoly markups and welfare'))
# Native tutorial methods retain distinct worked reasoning, not a second general lecture.
add('\\subsection{Tutorial methods: revenue, elasticity and welfare --- 8 October 2026 (provisional)}\n')
add(take(1,'tutorial',9,143,'Tutorial methods'))
add('\\subsection{Tutorial integration and convergence checks --- 15 October 2026 (provisional)}\n')
add(take(2,'tutorial',10,71,'Tutorial formal proofs'))
section('Pricing instruments: discrimination, tariffs and bundling','Lectures 2--3 --- 12 and 19 October 2026 (provisional)')
add(take(2,'lecture',269,570,'Pricing and two-part tariffs'))
add('\\subsection{Heterogeneous usage: the new metering calculation}\n'+wrapitems(take(3,'lecture',18,34,'Metering calculation and inconsistent numerical illustration')))
add(take(3,'lecture',40,42,'Metering provenance'))
merged(3,'lecture',4,18,'W2 tariff proof and heterogeneous types','Repeated tariff definitions, examples, inclusion/exclusion and metering logic; new derivative and numerical inconsistency retained.')
add(take(2,'lecture',570,605,'Bundling'))
add('\\subsubsection{Valuation dispersion and bundling scope}\n'+wrapitems(take(3,'lecture',34,39,'Bundling covariance and examples')))
merged(2,'lecture',605,None if False else len((RUNS[2]/'lecture/body.tex').read_text().splitlines())+1,'W1 surplus proofs and pricing sections','Recap duplicates existing results; Note 1 section 2 continuity is linked rather than reprinted.')
add(note('Note 1 sections 3--5, deferred from Week 1, are integrated once in the markup, deadweight-loss and tariff sections above. Section 2 proofs remain in Foundations; their surplus identities are used, not reintroduced as a second proof. The supplied textbook chapters/readings are not part of the frozen corpus.'))

# Split reviewed tutorial bodies at semantic question boundaries.
def tutorialblocks(w):
 text=(RUNS[w]/'tutorial/body.tex').read_text()
 starts=list(re.finditer(r'^\\subsubsection\{',text,re.M));out=[]
 for i,m in enumerate(starts):
  block=text[m.start(): starts[i+1].start() if i+1<len(starts) else len(text)]
  qs=re.findall(r'\\input\{tutorial/question-([^}]+)\.tex\}',block)
  if qs:
   ident=qs[0];ans=re.search(r'\\paragraph\{',block)
   # W4 question wrappers have explicit answer label after the question.
   if w==4:
    end=block.index('\\end{minipage}')+len('\\end{minipage}')
    answer=block[end:]
   else:
    assert ans,(w,ident);answer=block[ans.start():]
   out.append((ident,block,answer))
 return out
B={w:{i:(block,ans) for i,block,ans in tutorialblocks(w)} for w in [1,2,3,4]}
P3=json.loads((RUNS[3]/'tutorial/practice-pairing.json').read_text())['pairs']
P4=json.loads((RUNS[4]/'tutorial/question-ledger.json').read_text())['questions']
canonical={p['id']:p for p in P3}
canonical.update({p['id']:p for p in P4 if p['id'].startswith('PS3')})
for i,t in {'PS3-Q1':'Steroid incentives','PS3-Q2':'Spring-water Cournot duopoly','PS3-Q3':'Bertrand competition and entry'}.items():canonical[i]['heading']=t

def qgroup(ident,w):
 p=canonical[ident];questionpath=RUNS[w]/'tutorial'/('question-'+ident+'.tex');raw=dep(questionpath,'canonical complete native question').read_text()
 group={'id':ident,'units':p.get('subpart_ids',p.get('units')),'canonical_question':str(questionpath),'canonical_sha256':sha(questionpath),'answer_authorities':[],'occurrences':[]}
 add('\\par\\noindent\\begin{minipage}{\\linewidth}\n\\subsection{'+ident.replace('-',' ')+' --- '+p.get('heading',ident).replace('&','\\&')+'}\n\\label{mega-q-'+ident+'}\n\\textbf{Complete original question.}\\par\n')
 add(expand(raw,w,'tutorial'))
 add('\\end{minipage}\\par\n')
 add(note('Stable question '+ident+'; original wording retained once. Original source locators and every weekly occurrence are recorded in semantic-merge-ledger.json.'))
 # use canonical W3 official & checks first for PS1; W3 then W4 for PS2; PS3 W4 only
 weeks=([3,1,2] if ident.startswith('PS1') else [3,4] if ident.startswith('PS2') else [4])
 for week in weeks:
  keys=[ident]
  if week==2 and ident=='PS1-Q2':keys=['PS1-Q2a']
  for key in keys:
   if key not in B[week]:continue
   original,answer=B[week][key]
   group['occurrences'].append({'week':week,'body':str(RUNS[week]/'tutorial/body.tex'),'original_id':key,'question_sha256':sha(RUNS[week]/f'tutorial/question-{key}.tex'),'disposition':'canonical retained' if week==w else 'repeated complete question or subpart merged into canonical'})
   label='Week '+str(week)+' / Tutorial '+str(week)+' --- '+{1:'8 October',2:'15 October',3:'22 October',4:'29 October'}[week]+' 2026 (provisional)'
   add('\\subsubsection{'+label+'}\n\\label{mega-answer-'+ident+'-W'+str(week)+'}\n')
   add(expand(answer,week,'tutorial'))
   group['answer_authorities'].append({'week':week,'sha256':hashlib.sha256(answer.encode()).hexdigest(),'complete_answer_fragment_preserved':True,'authority': ('official standalone, separate tutorial-written and independent checks' if week==3 and ident.startswith('PS1') else 'tutorial-written and independent checks' if (week==1 and ident=='PS1-Q1') or week==2 or (week==3 and ident=='PS2-DE-Q1') or (week==4 and ident.startswith('PS2')) else 'independent nonofficial')})
 questions.append(group)

section('Problem Set 1: complete questions with all answer authorities','Tutorials 1--3 --- 8, 15 and 22 October 2026 (provisional)')
add('Official standalone solutions supplied in Week 3 are distinguished from tutorial-written answers and independent, nonofficial reasoning. Necessary corrections and assumptions remain visible in both editions.\n')
for ident in ['PS1-Q1','PS1-Q2','PS1-Q3','PS1-Q4']:qgroup(ident,1)
section('Causal demand and supply estimation','Lecture 3 --- 19 October; Tutorials 2--3 --- 15 and 22 October 2026 (provisional)')
add(take(3,'lecture',44,349,'Demand estimation and Uber'))
add('\\subsection{Tutorial 2: identification applications --- 15 October 2026 (provisional)}\n'+take(2,'tutorial',141,346,'Chart prompts, causal questions and identification examples'))
add(take(3,'tutorial',196,204,'Economics classes and earnings'))
section('Problem Set 2, part I: demand estimation','Tutorials 3--4 --- 22 and 29 October 2026 (provisional)')
for ident in ['PS2-DE-Q1','PS2-DE-Q2','PS2-DE-Q3','PS2-DE-Q4']:qgroup(ident,3)
section('Competition economics and defining the market','Lectures 3--4 --- 19 and 26 October 2026 (provisional)')
add(take(3,'lecture',349,504,'Market definition and supplied market-evidence supplement'))
add('\\subsection{Practical review and additional oral applications --- 26 October 2026 (provisional)}\n')
add(wrapitems(take(4,'lecture',9,11,'Merger review workflow'))+take(4,'lecture',13,14,'Deadline discrepancy'))
# Retain genuinely new spoken examples, questions and qualifications; consolidate shared definitions and cases.
add('\\subsubsection{Outage versus a small price rise}\n'+wrapitems(take(4,'lecture',23,25,'PVC oral question and answer'))+take(4,'lecture',26,27,'PVC transcript qualification'))
add('\\subsubsection{Airline survey design and the contemporaneous control}\n'+wrapitems(take(4,'lecture',31,40,'Lufthansa survey and numerical follow-up')))
add('\\subsubsection{Additional case qualifications}\n'+wrapitems(take(4,'lecture',57,63,'Hydrocortisone oral mechanisms')))
add('\\textbf{Quality segments.} Fiat Punto/Ferrari and Ferrari/Maserati illustrate different candidate substitution comparisons; functional similarity and proximity alone do not identify competitive constraints. A congested-airport slot can be an entry barrier; releasing slots to independent rivals is a possible remedy, not a universal cure. The oral airline narrative describes proposed divestitures making a transaction unattractive, not a general legal rule.\n')
add(take(4,'lecture',65,66,'Market evidence oral provenance'))
merged(4,'lecture',4,67,'W3 market evidence plus unique W4 applications','Consolidated relevant-market definition, outage/diversion logic, stated/revealed definitions, price-correlation mechanism, stationarity and water/airport correlation cases; kept W3 original figures/table and exact case data, W4 survey controls and all oral questions, institutional details and caveats.')
add(take(1,'tutorial',256,267,'Separate relevant-market tutorial extra'))

section('Simultaneous oligopoly: Cournot and Bertrand','Lectures 4--5 --- 26 October and 2--5 November 2026 (provisional)')
add(take(4,'lecture',67,367,'Oligopoly models, BP/Shell and asymmetric Cournot'))
add('\\subsection{Airlines: the relevant constraint and time horizon}\n'+take(5,'lecture',18,65,'Airline oral question, asymmetric-cost candidates and capacity/tender examples'))
merged(5,'lecture',6,18,'W4 model comparison','Repeated Cournot/Bertrand definitions and capacity intuition consolidated; airline question/answer and new cost, capacity and procurement applications retained.')
section('Problem Set 2, part II: game theory','Tutorials 3--4 --- 22 and 29 October 2026 (provisional)')
for ident in ['PS2-GT-Q1','PS2-GT-Q2','PS2-GT-Q3']:qgroup(ident,3)
section('Problem Set 3: independent practice','Week 4 supplied practice; PS3 headed November 2026')
add(note('No supplied official PS3 solutions are available. The following three answers are independent and nonofficial; their presence does not close the official-source gap.'))
for ident in ['PS3-Q1','PS3-Q2','PS3-Q3']:qgroup(ident,4)

section('Sequential games, credibility and reputation','Lecture 4 supplied slides; Lecture 5 oral continuation --- 26 October and 2--5 November 2026 (provisional)')
add(take(4,'lecture',367,438,'Entry and complete-information chain-store scenarios'))
# Retain source-week provenance but no second tree, repeated definition or repeated full scenario.
add('\\subsubsection{Lecture 5 continuations of the same entry questions}\n\\label{me2-w05-q-entry}\\label{me2-w05-q-chain-store}\n')
add('The Lecture 5 questions ask whether the same Out/War entry plan is Nash and subgame perfect, then ask what happens in locations 20, 19 and all earlier locations. They refer to the complete scenarios and adjacent answers above rather than creating new questions. The incumbent\'s historical entry expenditure is already sunk; accommodation need not mean perfect collusion or half of monopoly profit.\n')
add(note('The repeated Lecture 5 definitions, entry matrix/tree, complete-information chain-store payoffs and backward-induction answers are semantically merged with Lecture 4 above. Lecture 4 supplied the written scenarios before Lecture 5 taught them orally. Payoff order remains explicit in each retained tree.'))
merged(5,'lecture',65,134,'W4 sequential/entry/chain-store blocks','Same strategy, NE/SPNE and backward-induction concepts and exact scenarios; oral question occurrence aliases retained and unique sunk-cost/accommodation qualifications added.')
add('\\subsection{Uncertainty and industrial commitment: oral intuition}\n'+wrapitems(take(5,'lecture',135+1,147,'Uncertain types, horizons and industrial commitment')))
add('\\textbf{Updating scope.} A fight reveals no information if both types fight with probability one; accommodation reveals the normal type only if committed types never accommodate and the event has positive probability.\n')
merged(5,'lecture',148,156,'Note 4 Bayes derivation','General posterior fraction repeats the fully worked Note 4 derivation; uninformative pooling and event-positivity cases retained explicitly.')
add('\\subsection{Supplementary Note 4: formal reputation analysis --- non-assessed}\n\\textbf{Supplementary, not orally taught in the supplied Week 4 recordings.} The advanced formal model is explicitly non-assessed; Week 5 discusses the intuition, not the full Bayesian equilibrium.\n')
add(take(4,'lecture',438,516,'Complete nonassessed reputation derivation and curve'))
section('Repeated competition, collusion and policy','Lecture 5 --- 2--5 November 2026 (provisional folder range)')
add(take(5,'lecture',157,378,'Repeated-game theory, calculations and case questions'))
section('Supplementary algorithmic pricing and collusion','Lecture 5 supplied deck --- 2--5 November 2026 (provisional folder range)')
add('\\textbf{Supplementary supplied deck, not orally taught in either supplied Lecture 5 transcript.} Both streams defer this material to the next lecture. It is retained as written study material, not mislabelled as delivered teaching.\n')
add(take(5,'lecture',379,None,'Algorithmic pricing supplementary deck'))
section('Course organisation and supplied assignment instructions','Tutorial 3 --- 22 October 2026 (provisional)')
add(take(3,'tutorial',402,435,'Complete assignment instructions and allocations'))
add('\\sourceinfo{No Tutorial 5 or its official answers were supplied. No missing recording, authoritative timetable, external textbook section or later solution is inferred. Exact dates remain provisional where supported only by staged event folders.}\n')
add(r'''\iffullnote
\clearpage\section{Source gaps and integration review}
\begin{itemize}
\item No Tutorial 5 or Tutorial 5 official answer set was supplied.
\item PS1's former deferred-official-answer gap is closed: all four standalone official answers from Week 3 are adjacent to the original questions and all distinct earlier answers. Note 1 is available across the lecture corpus; its earlier tutorial-local absence is not a present module-level gap.
\item No standalone PS2 official solution sheet was supplied. Tutorial 3 supplies DE Q1; Tutorial 4 supplies DE Q2--Q4 and GT Q1. GT Q2--Q3 remain independent answers only. These distinctions remain visible in both editions.
\item PS3 has three questions and eleven subparts, with independent nonofficial answers only. No later official answer set is inferred.
\item Exact lecture/tutorial days are provisional event-folder dates. The Week 5 folder range is not an independently verified teaching timetable; November dates on supplementary notes do not verify the October lecture days.
\item Textbook chapter 11, Lecture 3's referenced section 4.6 and full Uber paper, and Lecture 4's textbook sections 12.2, 12.3, 13.5 and 13.6 were not supplied as full external readings. References in Tutorial 2 are not additional inspected sources.
\item Historical legal deadlines, fine amounts and case anecdotes are attributed teaching illustrations, not independently established current legal or market facts. The hydrocortisone chart does not specify the share denominator; survey examples do not supply actual Lufthansa survey estimates.
\item The formal Note 4 reputation construction is non-assessed and restricted to its derived prior range; no equilibrium is claimed for omitted parameter regions. The algorithmic-pricing deck is supplementary, not orally taught in the supplied Week 5 streams.
\item Original numerical/model defects remain qualified: Note 1 tariff arithmetic, PS1 restaurant cost conflict, PS1 cautious-bundle value, regression direction, price-correlation matrix consistency, and the Bertrand grid/tie/nonexistence subtleties. Independent repairs never become official answers.
\end{itemize}
\fi
''')

# Remove obsolete author-to-parent future instructions only as typed audit commentary.
body='\n'.join(chunks)
# The retained weekly provenance remains historical evidence, not a claim that future assembly is pending.
body=body.replace('The final mega must retain','Historical assembly instruction (now implemented): retain').replace('The final mega retains','This mega retains').replace('Future assembly must retain','Historical assembly instruction (now implemented): retain')
# Layout-only changes, never delete question or answer text.
body=body.replace(r'\end{minipage}',r'\end{minipage}\par')
body=body.replace(r'\begin{minipage}',r'\par\noindent\begin{minipage}')
body=re.sub(r'(\\paragraph\{[^{}\n]*\})',lambda m:m.group(1)+r'\mbox{}\par',body)
body=body.replace(" R(y)=P_D(y)y,\\qquad AR(y)=\\frac{R(y)}{y}=P_D(y)\\quad(y>0),\\qquad\n MR(y)=\\frac{dR(y)}{dy}=P_D(y)+yP_D'(y).", " \\begin{gathered}R(y)=P_D(y)y,\\qquad AR(y)=\\frac{R(y)}{y}=P_D(y)\\quad(y>0),\\\\\n MR(y)=\\frac{dR(y)}{dy}=P_D(y)+yP_D'(y).\\end{gathered}")
body=re.sub(r'\\texttt\{([^{}]*@[^{}]*)\}',lambda m:r'\nolinkurl{'+m.group(1)+'}',body)
body=body.replace('health/environmental','health/\\allowbreak environmental')
body=body.replace(r'R(y)=P_D(y)y,\qquad AR(y)=\frac{R(y)}{y}=P_D(y)\quad(y>0),\qquad'+'\n'+r' MR(y)=\frac{dR(y)}{dy}=P_D(y)+yP_D\'(y).',r'\begin{gathered}R(y)=P_D(y)y,\qquad AR(y)=\frac{R(y)}{y}=P_D(y)\quad(y>0),\\'+'\n'+r' MR(y)=\frac{dR(y)}{dy}=P_D(y)+yP_D\'(y).\end{gathered}')
body=re.sub(r'(\\paragraph\{[^{}]*\}\\mbox\{\}\\par\s*)\\Needspace\{[^{}]+\}',lambda m:r'\Needspace{30\baselineskip}'+m.group(1),body)
body=re.sub(r'(?m)^\\subsection\b',lambda m:r'\Needspace{8\baselineskip}\subsection',body)
body=re.sub(r'(?m)^\\subsubsection',lambda m:r'\Needspace{6\baselineskip}\subsubsection',body)
body=re.sub(r'(?m)^\\paragraph',lambda m:r'\Needspace{5\baselineskip}\paragraph',body)
(ROOT/'body.tex').write_text(body)
# Every source manifest entry must agree with the immutable frozen snapshot AND the live source, when present.
sources=[]
for w,r in RUNS.items():
 for x in json.loads((r/'source-manifest.json').read_text()):
  p=r/'snapshot'/x['path']; actual=MODULE/x['path']
  entry={'week':w,**x,'snapshot':str(p),'snapshot_exists':p.exists()}
  if p.exists():entry['snapshot_sha256']=sha(p);entry['snapshot_agrees']=sha(p)==x['sha256'];dep(p,'frozen original source')
  if actual.exists():entry['live_source_agrees']=sha(actual)==x['sha256']
  sources.append(entry)
assert all(x.get('snapshot_agrees',True) and x.get('live_source_agrees',True) for x in sources)
dump('source-agreement.json',sources)
# Detailed original question occurrences from all pairing records, including non-PS tutorial charts/causal discussion.
occurrences=[]
for w in [1,2,3,4]:
 p=RUNS[w]/'tutorial/practice-pairing.json';data=json.loads(p.read_text())
 for pair in data.get('pairs',[]):
  ident=pair.get('id',pair.get('problem_id'))
  target=pair.get('problem_id',ident)
  if target=='PS1-Q2a':target='PS1-Q2'
  occurrences.append({'week':w,'id':ident,'canonical_target':target,'original_record':pair,'disposition':'one canonical question, distinct answer authority adjacent' if str(ident).startswith('PS') else 'unique application retained in its topic section'})
for x in json.loads((RUNS[5]/'lecture/question-ledger.json').read_text()):
 occurrences.append({'week':5,'id':x['id'],'canonical_target':{'me2-w05-q-entry':'micro2-w04-sequential','me2-w05-q-chain-store':'micro2-w04-chain'}.get(x['id'],x['id']),'original_record':x,'disposition':'scenario and same-authority answer merged across W4/W5; oral prompt retained as continuation' if x['id'] in ['me2-w05-q-entry','me2-w05-q-chain-store'] else 'unique complete question and answer retained natively'})
dump('semantic-merge-ledger.json',{'question_groups':questions,'original_question_occurrences':occurrences,'lecture_semantic_dispositions':dispositions,'native_ranges':ranges,'policy':'Native fragment reuse, semantic topic ordering, canonical question once, all distinct answer authorities adjacent; typed historical provenance does not imply present missing authorisation.'})
dump('dependency-hashes.json',list(deps.values()))
pre=r'''\documentclass[11pt,a4paper]{article}
\usepackage{fontspec,upquote}
\setmainfont{Liberation Serif}
\usepackage[british]{babel}
\usepackage[margin=24mm,headheight=14pt]{geometry}
\usepackage{microtype,amsmath,amssymb,mathtools,graphicx,float,booktabs,longtable,array,enumitem,xcolor,fancyhdr,tikz,multirow,needspace}
\usepackage[obeyspaces]{url}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000
\setlength{\emergencystretch}{3em}
\setlist[itemize]{leftmargin=*,itemsep=2pt,topsep=3pt,parsep=0pt}
\setlist[enumerate]{leftmargin=*,itemsep=2pt,topsep=3pt,parsep=0pt}
\setcounter{tocdepth}{2}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small Microeconomics 2}\fancyhead[R]{\small Weeks 1--5}\fancyfoot[C]{\thepage}
\newcommand{\reviewflag}[1]{}
'''
for full in [False,True]:
 macros=(r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\color{gray}\nolinkurl{#1}, #2\par}}'+'\n'+r'\newcommand{\sourceinfo}[1]{{\par\noindent\footnotesize\color{gray}#1\par}}') if full else r'\newcommand{\sourcecite}[2]{}'+'\n'+r'\newcommand{\sourceinfo}[1]{}'
 title=r'''\begin{document}
\begin{titlepage}\centering\vspace*{2cm}
{\LARGE\bfseries Microeconomics 2\par}\vspace{0.5cm}
{\Large Weeks 1--5: integrated study notes\par}\vspace{0.5cm}
{\large 2026--27\par}\vfill
'''+('Full edition: sources, qualifications and audit commentary.' if full else 'Clean study edition.')+r'''\par
Native editable mathematics, questions and worked answers.
\end{titlepage}
\pagenumbering{roman}\tableofcontents\clearpage\pagenumbering{arabic}
\input{body.tex}
\end{document}
'''
 (ROOT/('Microeconomics_2_Weeks_1-5'+('_FULL' if full else '')+'.tex')).write_text(pre+r'\newif\iffullnote'+('\\fullnotetrue' if full else '\\fullnotefalse')+'\n'+macros+'\n'+title)
print(ROOT)
print('question groups',len(questions),'units',sum(len(q['units']) for q in questions),'answer authorities',sum(len(q['answer_authorities']) for q in questions),'dependencies',len(deps))
