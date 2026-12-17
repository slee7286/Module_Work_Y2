"""Week 5 lecture evidence, coverage and private preview assembly.
Only writes beneath this script's lecture directory. Source files stay read-only.
"""
from pathlib import Path
import hashlib,json,re,subprocess
import pymupdf
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;R=O.parent
S='source/lectures/2026-11-02_05/'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
body=(O/'body.tex').read_text()
labels=set(re.findall(r'\\label\{([^}]+)\}',body))
# Every physical page has one explicit disposition, separately for each PDF.
topics=[(1,5,'overview'),(6,8,'sgd'),(9,11,'q-sgd'),(12,15,'early'),(16,18,'norms'),(19,22,'norms'),(23,26,'q-norms'),(27,30,'poly'),(31,32,'ols'),(33,36,'q-ols'),(37,39,'ridge'),(40,41,'ridge-geometry'),(42,45,'q-ridge'),(46,47,'penalties'),(48,49,'penalties'),(50,50,'standard'),(51,53,'lasso'),(54,60,'lasso-plots'),(61,64,'q-lasso'),(65,66,'ccd'),(67,68,'summary'),(69,70,'spectral'),(71,76,'spectral'),(77,80,'bayes'),(81,83,'subset'),(84,84,'q-subset-tuning'),(85,87,'bayes'),(88,90,'path')]
notes={4,15,26,36,45,47,66,70,80,87,90}
rhetorical={8,11,22,25,32,35,41,44,61,64}
outline={3,5,16,27,37};plan={2,68};answer_pages={10:'q-sgd',24:'q-norms',34:'q-ols',43:'q-ridge',63:'q-lasso'}
art={x['physical_page']:x for x in json.loads((O/'figure-ledger.json').read_text())}
ledger=[]
for name in ['lecture5.pdf','lecture5_sol.pdf']:
 doc=pymupdf.open(R/'snapshot'/S/name)
 assert len(doc)==90
 for p in range(1,91):
  key=next(k for a,b,k in topics if a<=p<=b);target='lec5:'+key
  assert target in labels,target
  kind='synthesised native study prose/equations';reason='Useful unique material retained in referenced topic; shared material consolidated, not copied twice.'
  if p in notes:kind='blank Notes page';reason='Only Notes heading; no lecture content or official answer inferred.'
  elif p in rhetorical:kind='rhetorical knowledge-check artwork omitted';reason='How do you know/Now you know image adds no examinable reasoning; actual adjacent question and answer retained.'
  elif p in outline:kind='navigation consolidated';reason='Repeated topic outline represented by note headings and table of contents.'
  elif p in plan:kind='course plan consolidated';reason='Course sequence and possible eleventh revision session retained in overview; repeated plan not duplicated.'
  elif p==1:kind='title metadata';reason='Lecture identity retained; folder date explicitly provisional.'
  elif p in answer_pages:
   if name=='lecture5.pdf':kind='blank solution placeholder';reason='No supplied answer in this PDF; supplied written solution is separately attributed to lecture5_sol.pdf.'
   else:kind='supplied written solution';reason='All supplied mathematical steps retained immediately after the complete corresponding question; spoken answers and independent checks labelled separately.'
  elif p in art:kind='original artwork plus native explanation';reason='Artwork crop preserved before dependent explanation; axes/colours/legends visually inspected.'
  elif p in [9,23,33,42,62]:kind='complete native question';reason='All subparts and stated data retained; question immediately followed by labelled supplied/spoken/independent answers.'
  ledger.append({'source':S+name,'physical_page':p,'printed_page_label':re.findall(r'(?:A?\d+) / 51',doc[p-1].get_text()),'target_label':target,'disposition':kind,'rationale':reason,'appendix_nonexaminable':p>=69,'extracted_page_sha256':hashlib.sha256(doc[p-1].get_text().encode()).hexdigest(),'figure_asset':art[p]['asset'] if p in art else None})
# Complete non-overlapping inclusive transcript ranges, including blank lines.
t1=[(1,1,'overview','transcript metadata'),(2,21,'overview','incidental pre-lecture conversation, omitted'),(22,111,'shadow','shadow-price explanations retained; previous-week original constraints not invented'),(112,119,'overview','historical midterm scope'),(120,219,'sgd','empirical loss, batching, hardware, shuffled GPA example, epoch schedule'),(220,401,'q-sgd','all useful question/answer clarification including batch denominator and third update'),(402,587,'early','validation curve, algorithm counters, patience and skipped-checkpoint qualifications'),(588,595,'overview','historical exam scope and transition'),(596,619,'sgd','cost/noisy-descent clarification'),(620,691,'norms','norm axioms, vector length, distances, convex balls'),(692,763,'norms','lp formula, limiting shapes, nonconvex quasi-ball'),(764,805,'q-norms','norm computations and non-norm distinction'),(806,1034,'poly','polynomial regression, approximation theorem, topology/Taylor/exponential examples and noisy-fit caveat'),(1035,1159,'poly','break chatter and incomplete discussion omitted; recoverable complexity/convexity repetitions consolidated'),(1160,1219,'ols','dimension regimes, Gram singularity, null directions, dummy example'),(1220,1333,'ridge','ridge objective, norm expansion, gradient formula, Slater and limits'),(1334,1391,'ridge-geometry','contours, constrained budget, early-stop analogy and brief ridge exercise; exact-equivalence wording corrected'),(1392,1493,'penalties','penalty families, LASSO geometry, selection and admissible-variable caveats'),(1494,1507,'standard','scale invariance and standardisation'),(1508,1633,'lasso','non-differentiability, supporting slopes, stationarity and all threshold cases'),(1634,1683,'lasso-plots','objective plots, penalty slope, threshold plots'),(1684,1729,'q-lasso','all five cases and sign/boundary corrections'),(1730,1763,'ccd','residual add-back, univariate solve, subtract-new and optional active-set loop'),(1764,1803,'summary','regularisation summary, large-number example, cross-validation and next-week inference'),(1804,1883,'summary','post-lecture social chatter omitted; no recoverable unique teaching'),(1884,1959,'ccd','post-lecture partial-residual/soft-threshold/convergence clarification retained; garbled final remarks not turned into a theorem')]
t2=[(1,1,'overview','transcript metadata'),(2,45,'overview','incidental pre-lecture chatter; Halloween cue retained in date audit'),(46,107,'shadow','shadow-price interpretation and utility example, sign-convention correction'),(108,115,'overview','historical midterm scope'),(116,211,'sgd','average gradients, CLT precision, hardware, shuffled GPA example and epoch schedule'),(212,281,'q-sgd','worked first/second updates and OLS mean'),(282,387,'early','training/validation behaviour, patience trace and algorithm'),(388,455,'norms','norm axioms, distances, convex balls'),(456,515,'norms','lp family and geometry'),(516,569,'q-norms','all norm calculations, absolute value and componentwise operations'),(570,675,'poly','K+1 coefficients, uniform approximation, oscillatory sine example, non-zero-noise caveat'),(676,723,'ols','classical and wider high-dimensional regimes, consistency assumptions made explicit'),(724,819,'q-ols','Gram/inverse exercise, determinant/rounding and dummy traps; machine-epsilon error corrected in OLS section'),(820,917,'overview','break and social chatter omitted'),(918,955,'overview','historical non-proof-based midterm guidance'),(956,1123,'ridge','norm expansion, ridge formula, constrained/penalised relation, Slater and endpoint limits'),(1124,1139,'ridge-geometry','early-stopping and constrained-fit picture; overstrong identity wording qualified'),(1140,1175,'q-ridge','full determinant/inverse exercise, stability explanation'),(1176,1279,'penalties','all penalties and LASSO/ridge corner geometry; ridge-zero overstatement qualified'),(1280,1297,'lasso','absolute-value kink'),(1298,1325,'standard','feature rescaling example and unpenalised intercept'),(1326,1465,'lasso','subgradient support, standardisation in algebra and all stationarity cases'),(1466,1519,'lasso-plots','all four objective lambdas and threshold plots'),(1520,1575,'q-lasso','five worked cases and rejected minus-0.9 answer'),(1576,1613,'ccd','cyclic updates, residual accounting and convergence; other algorithms noted as supplement'),(1614,1677,'summary','regularisation/inference summary, predictive lambda selection, revise OLS'),(1678,1711,'summary','post-lecture chatter/upload request omitted; no unique mathematical content')]
tr=[]
for name,ranges,expected in [('lecture_transcript_1.txt',t1,1959),('lecture_transcript_2.txt',t2,1711)]:
 lines=(R/'snapshot'/S/name).read_text().splitlines();assert len(lines)==expected
 nextline=1
 for lo,hi,key,reason in ranges:
  assert lo==nextline,(name,lo,nextline)
  nextline=hi+1
  assert 'lec5:'+key in labels
  tr.append({'source':S+name,'start_line':lo,'end_line':hi,'target_label':'lec5:'+key,'disposition':reason,'inclusive_line_count':hi-lo+1,'range_sha256':hashlib.sha256('\n'.join(lines[lo-1:hi]).encode()).hexdigest()})
 assert nextline==expected+1
questions=[]
for q,p,ap,nt in [('sgd',9,10,4),('norms',23,24,4),('ols',33,34,3),('ridge',42,43,3),('lasso',62,63,5)]:
 questions.append({'id':'lec5:q-'+q,'question_sources':[{'source':S+n,'physical_page':p} for n in ['lecture5.pdf','lecture5_sol.pdf']],'supplied_written_answer':{'source':S+'lecture5_sol.pdf','physical_page':ap},'question_only_solution_page':{'source':S+'lecture5.pdf','physical_page':ap,'status':'blank, not an independent answer source'},'numbered_or_bulleted_items':nt,'answer_labels':['Supplied written answer','Spoken answer','Independent verification'],'question_followed_immediately_by_answer':True})
questions.extend([{'id':'lec5:q-subset','question_pages':[81,82],'supplied_written_answer':None,'spoken_answer':None,'answer_authority':'Independent answer, explicitly labelled','prompts':['if k increases, optimal objective value','strong duality?','convexity: objective? constraint?']},{'id':'lec5:q-subset-tuning','question_pages':[84],'supplied_written_answer':None,'spoken_answer':None,'answer_authority':'Independent answer, explicitly labelled','prompts':['choosing k and KKT?']}])
review=[
 ('date','overview','Both transcripts refer to Halloween/forthcoming Friday; folder 2026-11-02 is provisional.','transcripts 1:112--118, 2:44, 112--114'),
 ('shadow-sign','shadow','Utility maximisation sign convention in transcript 2 made consistent, with original convention discussed.','transcript 2:60--90'),
 ('patience','early-alg','Counter is consecutive non-improvements against best, ties included; stops at p, not more than p.','PDFs physical p.14; transcript 1:526--534'),
 ('radius-symbol','norms','Original p.18 uses d/r inconsistently; use r for radius, d for dimension.','PDFs physical p.18'),
 ('norm-rounding','q-norms','Exact expression correct; printed 7.47 squared is not 55.86; retain unrounded intermediate.','lecture5_sol.pdf physical p.24'),
 ('rayleigh-restriction','spectral','Positive quadratic minimum needs a unit-vector restriction or Rayleigh quotient. Original formula preserved in sourceinfo.','PDFs physical pp.31,72'),
 ('machine-epsilon','ols','10^-16 is relative spacing scale near one, not smallest positive representable number.','transcript 2:778--794'),
 ('early-stop-not-identical','spectral','Exact spectral filters differ; lambda≈1/(k alpha) is a restricted small-eigenvalue heuristic. Counterexample executed.','PDFs physical pp.38,40,73--76; both recordings'),
 ('penalised-not-dual','ridge-geometry','Fixed-penalty minimisation is Lagrangian minimisation at a multiplier, not itself the dual maximisation. c/lambda relationship not necessarily one-to-one.','PDFs physical pp.39,67'),
 ('ridge-zero','ridge','Ridge generally not sparse but individual coefficients can be exactly zero.','transcript 2:1258'),
 ('scaling','lasso','Univariate soft threshold and CCD require half-average loss and unit empirical second moment, otherwise threshold/denominator differ.','PDFs physical pp.46,50,52--53,65,88'),
 ('rescale-intercept','ccd','p.65 rescale line ambiguous/inconsistent; corrected gamma_j sqrt(n)/||x^c_j|| and original-unit intercept.','PDFs physical p.65'),
 ('uniqueness','ccd','Convexity does not guarantee unique LASSO coefficients; identical-column counterexample. Fitted values unique.','PDFs physical pp.65,67'),
 ('transpose','spectral','Actual p.73 render omits transpose; original preserved separately; corrected quadratic and half-average normalisation visible.','PDFs physical p.73'),
 ('augmented-scale','spectral','p.72 request W^T v=X^T y misses /n; displayed W,v give X^T y/n.','PDFs physical p.72'),
 ('bayes-condition','bayes','p.77 denominator should condition on X; fixed-design suppression qualified.','PDFs physical p.77'),
 ('bayes-ridge-scale','bayes','p.78 sigma²/tau² is for RSS, hence divide by n for main-lecture average RSS. MAP versus posterior mean distinguished.','PDFs physical p.78'),
 ('subset-exact','q-subset','Only k ambiguous; conventional at-most-k interpretation explicit; exact-k can lack minimiser.','PDFs physical p.81'),
 ('backward-rss','subset','Deleting nested regressors raises or leaves optimal RSS, not reduces it; corrected wording visible.','PDFs physical p.83'),
 ('cp','q-subset-tuning','Printed Cp lambda includes model-size factor although objective multiplies cardinality again; corrected per-variable coefficient and residual-variance qualification visible.','PDFs physical p.84'),
 ('laplace-heading','bayes','p.85 under Subset Selection actually derives LASSO posterior mode; not a supplied subset-selection solution.','PDFs physical p.85'),
 ('lambda-max','path','Threshold depends on scaling; all-zero correlation case needs separate path handling.','PDFs physical pp.88--89'),
 ('integration','overview','Final six PDFs and current final physical-page mappings belong to parent; private preview is not final integrated review.','all final editions')]
queue=[{'id':a,'target_label':'lec5:'+b,'issue':c,'source_locator':d,'disposition':'resolved in body; retained for audit' if a not in ['date','integration'] else 'open metadata/integration check','final_pdf_physical_pages':None} for a,b,c,d in review]
source_hashes={S+n:sha(R/'snapshot'/S/n) for n in ['lecture5.pdf','lecture5_sol.pdf','lecture_transcript_1.txt','lecture_transcript_2.txt']}
save(O/'coverage.json',{'status':'all physical pages and transcript lines dispositioned; mathematical validation separately executed','source_hashes':source_hashes,'body_sha256':sha(O/'body.tex'),'pdf_pages':ledger,'transcript_ranges':tr,'question_mappings':questions,'figure_ledger':'figure-ledger.json','counts':{'pdf_sources':2,'physical_pages_each':90,'physical_pages_total':len(ledger),'transcript_1_lines':1959,'transcript_2_lines':1711,'transcript_ranges':len(tr),'full_main_questions':5,'appendix_prompt_groups':2,'original_artwork_crops':len(art)},'scope':'Lecture only; no tutorial content authored; appendix useful content retained separately and marked non-examinable.'})
save(O/'question-ledger.json',questions);save(O/'review-gaps.json',queue)
save(O/'authoring-manifest.json',{'source_hashes':source_hashes,'body_sha256':sha(O/'body.tex'),'contract_files':[str(p.relative_to(R)) for p in sorted((R/'authoring-contract').iterdir()) if p.is_file()],'preferences_snapshot_sha256':sha(R/'preferences-snapshot.json'),'native_content':'All reproduced prose, equations, questions, algorithm steps and tables are native LaTeX; only genuine artwork is cropped.','required_packages':['amsmath','amssymb','graphicx'],'parent_macros':{'sourcecite':'two arguments; full citation rendering, clean omission','sourceinfo':'one argument; full optional commentary, clean omission'},'packages_for_preview':['fontspec','babel','geometry','microtype','enumitem','xcolor','hyperref','xurl'],'unsafe_source_code_executed':False,'math_verifier':'verify-lecture.py','final_build_owner':'parent agent'})
# Assemble a private preview without modifying any parent-owned run files.
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\usepackage[british]{babel}
\usepackage[margin=24mm]{geometry}
\usepackage{microtype,amsmath,amssymb,mathtools,graphicx,enumitem,xcolor}
\usepackage[hidelinks]{hyperref}
\usepackage{xurl}
\setlist[itemize]{leftmargin=*,itemsep=2pt,topsep=3pt,parsep=0pt}
\setlist[enumerate]{leftmargin=*,itemsep=2pt,topsep=3pt,parsep=0pt}
\setcounter{tocdepth}{2}
\setlength{\parindent}{0pt}
\emergencystretch=3em
\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}
\newcommand{\sourceinfo}[1]{{\par\noindent\footnotesize\textcolor{gray}{#1}\par}}
\begin{document}
\pagenumbering{Roman}
\begin{titlepage}\centering\vspace*{3cm}{\LARGE Machine Learning: Week 5 Lecture\par}\bigskip{\large Regularisation\par}\bigskip 2 November 2026 (event-folder date, provisional)\vfill Private lecture-author preview; full provenance edition\end{titlepage}
\pagenumbering{roman}\tableofcontents\clearpage\pagenumbering{arabic}
'''
for asset in art.values():body=body.replace('{'+asset['asset']+'}','{'+str(R/asset['asset'])+'}')
(O/'lecture-preview.tex').write_text(preamble+body+'\n\\end{document}\n')
# Contact sheet of final crops for visual bounds checks.
assets=list(art.values())
for start in range(0,len(assets),8):
 sheet=Image.new('RGB',(1400,4*270),'white');d=ImageDraw.Draw(sheet)
 for j,f in enumerate(assets[start:start+8]):
  im=Image.open(R/f['asset']);im.thumbnail((690,240));x=(j%2)*700;y=(j//2)*270;sheet.paste(im,(x,y+25));d.text((x+5,y+5),f['id'],fill='black')
 sheet.save(O/f'crop-review-{start//8+1}.jpg')
print(json.dumps({'pages':len(ledger),'transcript_lines':sum(x['inclusive_line_count'] for x in tr),'ranges':len(tr),'figures':len(art),'question_groups':len(questions),'body_bytes':(O/'body.tex').stat().st_size}))
