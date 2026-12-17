from pathlib import Path
import json,re,hashlib,pymupdf as fitz
R=Path(__file__).resolve().parent.parent; T=R/'tutorial'
S='source/tutorials/2026-10-15_02/tutorial 2 slides.pdf'; D=fitz.open(R/'snapshot'/S)
W=R.parent/'week-1-20261108T160556Z'/'tutorial'
old=json.loads((W/'practice-pairing.json').read_text())
figs=json.loads((T/'figure-provenance.json').read_text()); fm={f['physical_page']:f for f in figs}
def esc(s):
 return ''.join({'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}'}.get(c,c) for c in s)
def loc(pp):return {'path':S,'physical_pages':pp}
defer={'path':'source/tutorials/2026-10-22_03/PS1 solutions.pdf','week':3,'status':'deferred_permission_gate','read':False,'future_merge':'Authorise first, then attach each actual solution by PS1-Qn/subpart, retaining tutorial-written and independent authorities and visible conflicts.'}
pairs=[]
for id,pages,ans in [('PS1-Q1',[8],[9,10]),('PS1-Q2a',[12],[13])]:
 src=next(p for p in old['pairs'] if p['id']==('PS1-Q1' if id=='PS1-Q1' else 'PS1-Q2'))
 q=src['complete_question'] if id=='PS1-Q1' else src['complete_question'].split(' Suppose you charge the optimal price')[0]
 subs=src['subparts'] if id=='PS1-Q1' else [src['subparts'][0]]
 newsubs=[]
 for sub in subs:
  ss=dict(sub); ss.update(question_source_locators=[loc(pages)],answer_authority='supplied Week 2 tutorial-written answer; independent nonofficial qualifications separate',answer_source_locators=[loc([9] if ss['id'] in ['PS1-Q1a','PS1-Q1b'] else [10] if id=='PS1-Q1' else [13])],answer_anchor='ans:W2-'+id,complete_question_context=q,deferred_crossweek_links=[dict(defer)])
  if id=='PS1-Q2a': ss['complete_question_subpart']=q[q.index('(a)'):]
  newsubs.append(ss)
 pairs.append({'id':id,'problem_id':src['id'],'heading':src['heading'],'complete_question':q,'question_tex':'tutorial/question-'+id+'.tex','question_source_locators':[loc(pages)],'subpart_ids':[s['id'] for s in newsubs],'subparts':newsubs,'answer_authority':'supplied Week 2 tutorial-written answer; independent nonofficial checks separate','answer_source_locators':[loc(ans)],'answer_anchor':'ans:W2-'+id,'answer_file':'tutorial/body.tex','previous_week_pair':{'path':str(W/'practice-pairing.json'),'id':src['id']},'deferred_crossweek_links':[dict(defer)]})
for id,heading,pp,ap,q,authority in [
 ('T2-GUESS1','Unknown series paired with air-bag recalls',[15],[16],'Guess ”?”: unknown series correlates with Automotive recalls for issues with the Air Bags.','supplied chart reveal: Popularity of the first name Killian; causal interpretation independently qualified'),
 ('T2-GUESS2','Unknown series paired with Coca-Cola stock',[17],[18],'Guess ”?”: unknown series correlates with The Coca-Cola Company\'s stock price (KO).','supplied chart reveal: Google searches for who is jk rowling; causal interpretation independently qualified'),
 ('T2-CAUSAL1','Patent lawsuits and profits',[25,26],[26],'Does spending on patent lawsuits hurt a firm’s profits? Assume that in the data, firms that spend more on lawsuits earn more. What do we believe is going on? Three arguments:','supplied tutorial-written causal discussion, not an identified numerical effect'),
 ('T2-CAUSAL2','Does the badge sell?',[27],[27,28,29],'An online shop puts a “delivered tomorrow” badge on some products. Products with the badge sell twice as much. We want to understand the effect of the badge on sales. But the shop only promises next day delivery on products it keeps in the warehouse near you. Also, it turns out that the shop keeps the popular products there, which sell well anyway.','supplied tutorial-written causal discussion; added assumptions and IV explanation independently nonofficial')]:
 pairs.append({'id':id,'heading':heading,'complete_question':q,'question_source_locators':[loc(pp)],'question_figure_ids':[f'T2-F{p:03}' for p in pp if p in fm],'subpart_ids':[id],'answer_source_locators':[loc(ap)],'answer_authority':authority,'answer_anchor':'ans:'+id,'answer_file':'tutorial/body.tex','deferred_crossweek_links':[]})
counts={'source_physical_pages':36,'numbered_problem_blocks':2,'numbered_subparts_supplied':5,'interactive_chart_guess_questions':2,'causal_discussion_setups':2,'pairing_records_total':6,'distinct_numbered_subpart_ids':['PS1-Q1a','PS1-Q1b','PS1-Q1c','PS1-Q1d','PS1-Q2a'],'not_additional_questions':'page 13 repeats Q2(a); page 20 Convinced? and page 22 heading are rhetorical teaching prompts, not separately numbered exercises; administrative pages contain no exercises'}
(T/'practice-pairing.json').write_text(json.dumps({'version':1,'scope':'Week 2 tutorial only','counts':counts,'pairs':pairs,'official_answer_source_gap':defer,'future_mega_ordering':'One ordered problem-set section: PS1-Q1 all subparts, PS1-Q2 all subparts, PS1-Q3, PS1-Q4, then later sets; one complete question then its distinct available authorities. Deduplicate by stable IDs, never by week/page count.'},ensure_ascii=False,indent=2)+'\n')
(T/'question-ledger.json').write_text(json.dumps([s for p in pairs for s in p.get('subparts',[p])],ensure_ascii=False,indent=2)+'\n')
topics={1:'Title and attribution',2:'Outline',3:'Recap divider',4:'Constant-elasticity derivation',5:'Markup derivation',6:'Surplus integrals',7:'PS1 Q1 divider',8:'Complete PS1 Q1(a)--(d)',9:'PS1 Q1(a),(b) supplied answers',10:'PS1 Q1(c),(d) supplied answers',11:'PS1 Q2(a) divider',12:'PS1 Q2 setup and (a)',13:'Repeated Q2(a), supplied answer',14:'Identification divider',15:'Guess chart 1',16:'Killian chart reveal',17:'Guess chart 2',18:'Rowling-search chart reveal',19:'Business degrees and accountants chart',20:'Same degrees series, McDonalds and piracy charts',21:'Superstition examples',22:'Boots intervention definition',23:'Multiple causes and light-switch example',24:'Distributional causality and counterfactual difficulty',25:'Patent-lawsuit question',26:'Tech-firm confounding model',27:'Delivery-badge setup and DAG',28:'Causal/back-door routes',29:'Randomisation, control, proposed IV',30:'Mediator and collider',31:'Identification checklist',32:'Textbook vocabulary',33:'Tutorial recap',34:'Next tutorial scope',35:'Closing greeting',36:'References'}
coverage=[]
for n in range(1,37):
 coverage.append({'physical_page':n,'topic':topics[n],'actual_text_read':True,'actual_render_inspected':True,'native_source_block':f'tutorial/native-source-pages.tex#T2-P{n:03}','body_location':topics[n] if n not in [1,2,3,7,11,14,34,35,36] else 'opening sourceinfo or closing sourceinfo; source-page record retains exact administrative text','figure_id':f'T2-F{n:03}' if n in fm else None,'source':S,'disposition':'native teaching content and/or original-artwork figure' if n not in [1,2,3,7,11,14,34,35,36] else 'administrative/reference record; not an invented exercise'})
(T/'coverage.json').write_text(json.dumps({'source':S,'page_count':36,'counts':counts,'pages':coverage},ensure_ascii=False,indent=2)+'\n')
gaps=[{'id':'DATE','source':loc([1]),'issue':'October 2026 corroborated; 15 October comes only from the event folder.','status':'provisional exact day'}, {'id':'PS-PDF','issue':'No Week 2 PS PDF in frozen manifest. Repeated PS1 question transcription aligned to authorised Week 1 body/pairing.','status':'no invented missing source'}, {'id':'FUTURE-SOLUTIONS','issue':'Standalone Week 3 PS1 solutions unauthorised and unread.','dependency':defer}, {'id':'ELASTICITY','source':loc([8,9,10]),'issue':'Finite percentage ratios are approximations, not exact isoelastic log changes.','resolution':'retained supplied delta=3, sigma=0.5; alternative exact delta labelled independently'}, {'id':'COST-CONFLICT','source':loc([8,10]),'issue':'Constant marginal cost and upward supply interpreted as marginal cost are incompatible exact models.','resolution':'retain supplied approximate £8; separate independent coherent exact alternatives'}, {'id':'BRACKET','source':loc([5]),'issue':'Reciprocal -1/delta applies to inner derivative term, not the entire bracket.','resolution':'original wording preserved in source record; correction visible'}, {'id':'ARROW','source':loc([26]),'issue':'Arrow shows association is not an adequate definition of a causal DAG arrow.','resolution':'original wording preserved; causal assumption distinction visible'}, {'id':'FRONT-DOOR','source':loc([28,31]),'issue':'Informal front-door route is not technical front-door criterion; outgoing first edge not sufficient for a wholly causal path.','resolution':'visible qualification'}, {'id':'IV','source':loc([29]),'issue':'Late lorry need not satisfy exclusion/independence; no effect estimate supplied.','resolution':'validity restrictions visible, no fabricated numeric effect'}, {'id':'COLLIDER','source':loc([30,31]),'issue':'Descendant conditioning can also open a collider path; adjustment requires positivity and correct graph.','resolution':'visible supplementary precision'}, {'id':'REFERENCES','source':loc([36]),'issue':'Cited references are references, not additional inspected course readings.','status':'not fetched'}]
(T/'review-gaps.json').write_text(json.dumps(gaps,ensure_ascii=False,indent=2)+'\n')
# Full native page-level source record: mathematical pages are hand-transcribed, not OCR math.
manual={
4:r'''Constant elasticity demand: $D(p)=dp^{-\delta}$.
Constant elasticity means the same $\delta$ at every price: $\delta=-\frac{dy}{dp}\frac py$ for all $p$.
(1) Separate the variables: $\frac{dy}{y}=-\delta\frac{dp}{p}$.
(2) Integrate both sides: $\int\frac{dy}{y}=-\delta\int\frac{dp}{p}$, so $\ln y=-\delta\ln p+k$.
(3) Take exponentials of both sides: $y=e^ke^{-\delta\ln p}\Longrightarrow y=dp^{-\delta}$, $d=e^k>0$.
The exponential undoes the log, hence $e^{-\delta\ln p}=p^{-\delta}$.
In logs it is a straight line with slope $-\delta$: $\ln y=\ln d-\delta\ln p$. The same steps give $S(p)=sp^\sigma$.''',
5:r'''Markup: $\mu=\delta/(\delta-1)$.
(1) The firm's problem, writing $p$ for $P_D(y)$: $\max_y py-c(y)$.
(2) Set the derivative to zero: $\underbrace{p+y\frac{dp}{dy}}_{MR}=\underbrace{\frac{dc}{dy}}_{c'(y)}$.
(3) Factor out the price: $p[1+\frac yp\frac{dp}{dy}]=c'(y)$.
(4) The bracket term is the reciprocal of $-\delta$: $\frac yp\frac{dp}{dy}=\frac{1}{(p/y)(dy/dp)}=-\frac1\delta$.
(5) Substitute and rearrange: $p[1-\frac1\delta]=c'(y)\Longrightarrow\mu=\frac{p}{c'(y)}=\frac\delta{\delta-1}$.''',
6:r'''Surplus: $CS=\frac{p^*y^*}{\delta-1}$, $PS=\frac{p^*y^*}{1+\sigma}$.
(1) Rows, with $D(p)=dp^{-\delta}$: $CS=\int_{p^*}^{\infty}dp^{-\delta}\,dp=d[\frac{p^{1-\delta}}{1-\delta}]_{p^*}^{\infty}$.
(2) The upper limit is 0 because $\delta>1$: $CS=\frac{d(p^*)^{1-\delta}}{\delta-1}$.
(3) Use $y^*=d(p^*)^{-\delta}$, so $d(p^*)^{1-\delta}=p^*y^*$: $CS=\frac{p^*y^*}{\delta-1}$.
(1) Rows, with $S(p)=sp^\sigma$: $PS=\int_0^{p^*}sp^\sigma\,dp=s[\frac{p^{1+\sigma}}{1+\sigma}]_0^{p^*}$.
(2) The lower limit is 0: $PS=\frac{s(p^*)^{1+\sigma}}{1+\sigma}$.
(3) Use $y^*=s(p^*)^\sigma$, so $s(p^*)^{1+\sigma}=p^*y^*$: $PS=\frac{p^*y^*}{1+\sigma}$.''',
8:r'Problem set 1: Monopoly (1)\par\input{tutorial/question-PS1-Q1.tex}',
9:r'''Q1 (a) and (b).
(a) Smaller. One more dish means a lower price on every dish, not only the new one:
$MR=\underbrace{p}_{\text{the new meal}}+\underbrace{y\frac{dp}{dy}}_{\text{price cut}\times\text{meals already sold}}=p(1-\frac1\delta)=\frac23p$ ($\delta=3$).
(b) Markup $\mu=\frac\delta{\delta-1}=\frac32$, so $p=1.5\times\pounds5=\pounds7.50$.''',
10:r'''Q1 (c) and (d).
(c) \pounds7.50 maximises profit, not welfare: $p_M^*=\pounds7.50>c'(y)=\pounds5$. A diner who values a dish at \pounds6 is turned away although it costs \pounds5 to make --- that trade would have made both sides better off. Welfare is maximised at $p=c'(y)$; the monopolist restricts output to force the price up.
(d) $\sigma=5\%/10\%=0.5$, $\delta=3$, $\mu=1.5$, $p^*y^*=5\times30=150$:
$DWL\simeq p^*y^*(\frac12)(\frac{\sigma\delta}{\sigma+\delta})(\mu-1)^2=150\times\frac12\times\frac{1.5}{3.5}\times0.25\simeq\pounds8$.''',
12:r'Problem set 1: Monopoly (2)\par\input{tutorial/question-PS1-Q2a.tex}',
13:r'''(a) Suppose you have no way of stopping consumers entering the theme park. What is the optimal price for you to charge for rides?
Without an entry fee this is the monopolist's problem. With $\delta=5$:
$\mu=\frac\delta{\delta-1}=\frac54=1.25$, so $p=1.25\times\pounds10=\pounds12.50$ per ride.
Demand for rides is more elastic than for Polish food (5 to 3), so the markup is smaller (25\% to 50\%).''',
33:r'''Tutorial 2 Recap.
(1) $D(p)=dp^{-\delta}$ is the only curve with the same elasticity at every price.
(2) $MR=p(1-1/\delta)$, so the markup is $\delta/(\delta-1)$; surpluses are shares of revenue.
(3) Two lines moving together are the front door plus every open back door.
(4) Draw the story, then close the back doors.'''}
record=['% Audit-only native ordered page record. Do not append to clean study notes.','\\subsubsection{Native source-page record: Tutorial 2}']
for n,p in enumerate(D,1):
 record += [f'\\paragraph{{Physical source page {n}: {topics[n]}}}\\label{{T2-P{n:03}}}',f'\\sourcecite{{{S}}}{{physical p.~{n}}}']
 if n in manual: record.append(manual[n].replace('\n','\n\n'))
 else:
  crop=fitz.Rect(fm[n]['crop_bp']) if n in fm else None
  for b in p.get_text('dict')['blocks']:
   if b['type']!=0 or b['bbox'][1]>245:continue
   lines=[]
   for l in b['lines']:
    s=''.join(sp['text'] for sp in l['spans'] if crop is None or not crop.contains(fitz.Rect(sp['bbox'])) or (n==29 and sp['bbox'][0]>300 and sp['bbox'][1]>105) or (n==30 and sp['bbox'][0]<230 and sp['bbox'][1]>75))
    if s:lines.append(s)
   if lines:record.append(esc(' '.join(lines)).replace('→',r'$\to$').replace('←',r'$\leftarrow$')+'\n\n')
  if n in fm:record.append(f'\\input{{tutorial/figures/p{n:03}.tex}}')
 record.append('\\par\\medskip')
(T/'native-source-pages.tex').write_text('\n'.join(record)+'\n')
deps=[]
for p in [R/'snapshot'/S,W/'practice-pairing.json',W/'question-ledger.json',W/'body.tex',W/'question-PS1-Q1.tex']:
 deps.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'role':'read-only authorised source or Week 1 stable-ID dependency'})
assembly={'component':'tutorial/body.tex','native_audit_record':'tutorial/native-source-pages.tex','date':'2026-10-15','date_authority':'provisional folder date; deck October 2026','packages':['amsmath','amssymb','graphicx','booktabs','array','needspace','xurl','fontspec'],'wrapper_requirements':['Unicode fontspec and upquote; Nimbus Sans installed for source-metric figure labels','URL obeyspaces before hyperref','24mm margins','parindent 0','sourceinfo and sourcecite edition switches','resolve input/includegraphics from run root','parent owns dated section and TOC and final six PDFs'],'dependencies':deps,'future_mega':{'single_ordered_problem_set_section':True,'ordered_problem_ids':['PS1-Q1','PS1-Q2','PS1-Q3','PS1-Q4'],'week_2_attach':{'PS1-Q1':['PS1-Q1a','PS1-Q1b','PS1-Q1c','PS1-Q1d'],'PS1-Q2':['PS1-Q2a']},'rule':'Retain full original PS question from Week 1, then tutorial-written answers by teaching week, then separately labelled independent checks; attach authorised standalone solutions later, never replace an authority silently. Q2(b)--(d),Q3,Q4 are announced only in this deck.','deferred':defer},'counts':counts}
(T/'assembly-ledger.json').write_text(json.dumps(assembly,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(counts,indent=2))
