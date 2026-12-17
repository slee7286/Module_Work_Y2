#!/usr/bin/env python3
"""Create component-only audit wrappers and reproducible source accounting."""
from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;R=H.parent
pdfgroups=[(1,3,'strategy','frontmatter/outline consolidated'),(4,5,'strategy','synthesis'),(6,9,'cournot','synthesis'),(10,12,'reactions','corrected native diagram'),(13,15,'cournot','synthesis'),(16,18,'profits','synthesis'),(19,27,'oil','complete question/answer; incremental slide builds consolidated'),(28,30,'bertrand','synthesis'),(31,38,'bertrand','complete response cases with continuous-price correction'),(39,42,'bertrand','equilibrium proof'),(43,47,'comparison','synthesis'),(48,50,'sequential','synthesis'),(51,60,'sequential','complete scenario/answer and native tree'),(61,65,'spe','definition/proof'),(66,69,'chain','nonassessed supplement'),(70,76,'chain','complete scenario/answer and native tree'),(77,79,'reputation','nonassessed hidden-type setup'),(80,80,'reputation-curve','native graph with validity correction'),(81,81,'recap','synthesis; unavailable textbook pointers only')]
pages=[]
for lo,hi,sec,role in pdfgroups:
 for p in range(lo,hi+1):pages.append({'id':f'W04-L-p{p:03}','source':'Lecture 4.pdf','page':p,'target':'micro2-w04-'+sec,'disposition':role})
for name,n,prefix,sec in [('Note 3.pdf',3,'N3','asymmetric'),('Note 4.pdf',4,'N4','reputation')]:
 for p in range(1,n+1):pages.append({'id':f'W04-{prefix}-p{p:03}','source':name,'page':p,'target':'micro2-w04-'+sec,'disposition':'full mathematical supplement; source errors and assumptions explicit'})
# Exclusive partitions cover every transcript line, including silences and incidental speech.
groups={1:[(1,81,None,'nonteaching opening chatter'),(82,178,'market-evidence','merger screening/resources'),(179,288,'market-evidence','PVC outage/diversion and SSNIP caveat'),(289,364,'market-evidence','surveys/control'),(365,486,'market-evidence','price levels/correlation/confounding'),(487,552,'market-evidence','water clustering'),(553,662,'market-evidence','airline benchmark/routes/remedies'),(663,848,'market-evidence','hydrocortisone/differentiation/pay-for-delay'),(849,1028,'strategy','strategic interaction and capacity interpretation'),(1029,1144,'market-evidence','break discussion; regulatory debranding retained where intelligible; incidental speech excluded'),(1145,1247,'market-evidence','survey follow-up and numerical baseline'),(1248,1355,'cournot','unilateral FOC/product rule'),(1356,1478,'reactions','reaction diagram/Nash/cobweb'),(1479,1512,None,'incidental Nash biography'),(1513,1633,'cournot','symmetry after differentiation/residual elasticity; classroom interruptions excluded'),(1634,1721,'profits','N firms/price and profit/cartel comparison'),(1722,1811,'oil','complete oil worked example'),(1812,1953,'bertrand','price demand allocation/response cases'),(1954,2005,'bertrand','cost-price equilibrium/deviations'),(2006,2065,'comparison','paradox/concentration/strategic variable'),(2066,2140,'comparison','industry discussion/capacity/differentiation'),(2141,2169,None,'closing chatter')],2:[(1,43,None,'opening chatter'),(44,196,'market-evidence','market-definition continuation; merger review and resources'),(197,305,'market-evidence','PVC outage/diversion/caveat'),(306,452,'market-evidence','survey design and 5-to-4 illustration'),(453,593,'market-evidence','price levels/correlation/confounding'),(594,607,None,'classroom mouse interruption'),(608,669,'market-evidence','water clustering'),(670,811,'market-evidence','airline routes/benchmark; incidental interruptions excluded'),(812,885,None,'break and incidental chatter'),(886,1056,'strategy','administration and historical anecdotes excluded; oligopoly/game-theoretic principles retained'),(1057,1115,'strategy','strategic variable/capacity/bakery contrast'),(1116,1205,'cournot','FOC/product rule'),(1206,1323,'reactions','reaction diagrams/mutual best responses/cobweb; incidental interruptions excluded'),(1324,1439,'cournot','symmetry/residual elasticity/N firms'),(1440,1511,'profits','price/profit cartel comparisons'),(1512,1607,'oil','complete oil solution'),(1608,1763,'bertrand','allocation/response cases/120 undercut'),(1764,1863,'bertrand','equilibrium and uniqueness reasoning; mouse interruptions excluded'),(1864,1925,'comparison','paradox/lessons'),(1926,1987,None,'closing chatter')]}
trans=[]
for stream,rows in groups.items():
 for lo,hi,sec,desc in rows:
  trans.append({'id':f'W04-T{stream}-L{lo:04}-{hi:04}','stream':stream,'start':lo,'end':hi,'target':('micro2-w04-'+sec) if sec else None,'disposition':'retained/consolidated' if sec else 'excluded nonpedagogical speech','description':desc})
def dump(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
dump('coverage-ledger.json',{'scope':'Week4 lecture only; all written sources and both entire transcripts read','pages':pages,'transcripts':trans,'limitations':['A complete partition establishes no unaccounted pages/lines, not word-for-word transcript reproduction.','Within teaching ranges, repetitive delivery, silences and classroom interruptions are consolidated/excluded; unique economic explanations retained.','Textbook references are not supplied; no textbook coverage claimed.']})
figs=[('reaction-curves',[10,11,12],'micro2-w04-reactions','Exact native parametric isoelastic curves replace globally decreasing schematic; all axes and labels native.'),('profit-comparison',[17,18],'micro2-w04-profits','Native exact profit equations, comparison plots and table replace qualitative curve; both quantity-sharing and margin mechanisms retained.'),('bertrand-responses',[35,36,37,38,39],'micro2-w04-bertrand','Native piecewise allocation, set-valued response cases and proof replace misleading attained-BR schematic.'),('entry-tree',[58,59,60],'micro2-w04-sequential','Native TikZ complete actions/payoffs, with subgames explained.'),('chain-tree',[71,72,73],'micro2-w04-chain','Native TikZ, incumbent-first payoff order retained.'),('reputation-curve',[80],'micro2-w04-reputation-curve','Native TikZ function; invalid equilibrium extension dashed.')]
dump('figure-ledger.json',{'embedded_raster_assets':[],'full_page_screenshots':0,'figures':[{'id':'W04-F-'+fid,'source':'Lecture 4.pdf','pages':pp,'target':target,'treatment':why,'provenance':'Authored native reconstruction from supplied diagram and independently checked equations; not recovered source TeX.','pixel_verification':'not applicable: no raster embedded'} for fid,pp,target,why in figs],'decorative_assets':'No photographs needed. Source-contact.png is audit-only, never embedded in notes.'})
gaps=[('date','Folder 2026-10-26 is provisional; supplementary notes dated November do not verify teaching day.','micro2-w04-recap'),('textbook','Sections 12.2,12.3,13.5,13.6 unavailable; not silently treated as read.','micro2-w04-recap'),('case-law','Spoken legal deadlines, case outcomes, distances and market magnitudes not independently verified; optional details kept in sourceinfo.','micro2-w04-market-evidence'),('prior-regions','Note4 construction valid for positive priors <=1/4; no solution claimed for remaining priors.','micro2-w04-reputation-curve')]
dump('review-gaps.json',{'items':[{'id':'W04-G-'+k,'detail':detail,'target':target,'status':'visible limitation; parent/human review'} for k,detail,target in gaps],'not_gaps':['All 88 supplied PDF pages and both transcripts accounted for.','Sequential/reputation material included from written sources despite not being reached in recordings.','No missing supplied lecture question answers: authority labels distinguish supplied reasoning and independent clarification.']})
dump('source-errors.json',{'corrections':[{'id':'W04-C1','locator':'Lecture4 pp10-12','issue':'Global decreasing reaction functions not true for exact isoelastic demand','resolution':'Native exact curves and slope formula; local decreasing condition stated.'},{'id':'W04-C2','locator':'Lecture4 p27','issue':'3/(3-2)=1.50 typo and rounded 29% merger gain','resolution':'3/(3-1)=1.50; exact gain28%, rounded teaching calculation explained.'},{'id':'W04-C3','locator':'Lecture4 pp34-39','issue':'Continuous-price just-below best reply not attained','resolution':'Open interval no attained response; pB=c set-valued.'},{'id':'W04-C4','locator':'Note3 pp2-3','issue':'Interior share formula lacks active-set conditions','resolution':'Positive-share ratio bounds plus corner case.'},{'id':'W04-C5','locator':'Note4 p3','issue':'Cafe randomises between Enter and Accommodate wording','resolution':'Cafe actions Enter/Out; Accommodate belongs to Pret.'},{'id':'W04-C6','locator':'Lecture4 p80;Note4 p4','issue':'Probability-feasible curve not equilibrium over all theta<=1/2','resolution':'First-entry condition theta<=1/4; endpoint/off-path and belief qualifications.'}]})
dump('cross-week-ledger.json',{'prior_week_read_only_reference':'week-3-20261108T170934Z/lecture/body.tex (workflow/style only)','links':[{'prior':'Week3 market definition and demand identification','current':'micro2-w04-market-evidence','action':'Retain new market-evidence continuation; refer to identification principle without repeating prior proofs.'},{'prior':'Earlier monopoly markup','current':'micro2-w04-cournot','action':'Derive oligopoly version and reference same elasticity logic; no earlier body copied.'}],'later_weeks_accessed':False,'integration':'No Week5 claims or access; parent controls masters and any multiweek consolidation.'})
dump('assembly-ledger.json',{'body':'lecture/body.tex','mode':'native synthesis; parent supplies dated section/title/TOC','required_packages':['fontspec','upquote','amsmath','amssymb','graphicx','enumitem','xurl','hyperref','xcolor','tikz','needspace'],'required_tikz_libraries':[],'required_macros':{'sourceinfo':'one argument, full-only provenance; clean macro gobbles it','sourcecite':'two arguments if parent uses its standard renderer; body uses sourceinfo only'},'inputs':[],'embedded_assets':[],'labels_prefix':'micro2-w04-','question_answer_blocks':['outage caveat','survey control follow-up','monopoly-zero-output candidate','BP/Shell all four subparts then supplied answer','Bertrand general best responses','Bertrand 120-price comparison','industry/model discussion','Ikea/John Lewis complete scenario then answer','chain-store complete scenario then answer'],'final_pdf_ownership':'parent; these are audit-only PDFs'})
preamble=r'''\documentclass[10pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}[AutoFakeSlant=.2]
\setsansfont{DejaVu Sans}
\setmonofont{DejaVu Sans Mono}
\usepackage{upquote}
\PassOptionsToPackage{obeyspaces}{url}
\usepackage{amsmath,amssymb,graphicx,enumitem,xurl,xcolor,tikz,needspace}
\usepackage{hyperref}
\DeclareMathSizes{10}{10}{8}{6}
\DeclareMathSizes{9}{9}{8}{6}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt}
\setlist[itemize]{leftmargin=*,itemsep=3pt,topsep=3pt}
'''
for full in [False,True]:
 macro=r'\newcommand{\sourceinfo}[1]{\par{\footnotesize\color{gray}#1}\par}' if full else r'\newcommand{\sourceinfo}[1]{}'
 ending=r'''
\begin{document}
\title{Microeconomics 2: Week 4 lecture audit}
\author{Native study notes}
\date{26 October 2026 (provisional)}
\maketitle\tableofcontents\clearpage
\section{Lecture 4: Oligopoly and sequential games}
\input{body.tex}
\end{document}
'''
 (H/('audit-full.tex' if full else 'audit-clean.tex')).write_text(preamble+macro+'\n'+ending)
# Inputs are hashed, body is self-contained and does not transclude result fragments.
deps=[]
for p in [H/'body.tex',H/'verify-lecture.py',H/'prepare-audit.py',R/'preferences-snapshot.json',*sorted((R/'authoring-contract').iterdir())]:
 deps.append({'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for z in json.loads((R/'source-manifest.json').read_text()):
 if z['component']=='lecture':deps.append({'path':'snapshot/'+z['path'],'sha256':z['sha256'],'role':'frozen source'})
dump('dependency-ledger.json',{'inputs':deps,'transcluded_tex_files':[],'external_models':False,'builder':'/home/siheon/projects/module-knowledge/scripts/build-pdf.sh','python':'/home/siheon/projects/module-knowledge/.venv/bin/python','engine':'Tectonic 0.17.0'})
print(json.dumps({'pdf_pages':len(pages),'transcript_ranges':len(trans),'transcript_lines':sum(z['end']-z['start']+1 for z in trans)}))
