from pathlib import Path
import re,json,hashlib,datetime
import pymupdf as fitz
T=Path(__file__).resolve().parent;R=T.parent;S=R/'snapshot/source/tutorials/2026-10-22_03';W1=R.parent/'week-1-20261108T160556Z';W2=R.parent/'week-2-20261108T163340Z'
exec((T/'prepare-sources.py').read_text().split('# Original questions')[0])
# Native discrete best-response graph (independent, not source artwork).
br={x:(x+1 if x<6 else x-1 if x>6 else 6)for x in range(1,12)}
g=[r'\setlength{\unitlength}{1mm}\begin{picture}(87,77)',r'\put(8,8){\vector(1,0){70}}\put(8,8){\vector(0,1){65}}',r'\put(79,6){$i$}\put(4,73){$j$}']
for x in range(1,12):
 c=8+5*x;g += [r'\put('+str(c)+r',7){\line(0,1){2}}',r'\put(7,'+str(c)+r'){\line(1,0){2}}',r'\put('+str(c)+r',3){\makebox(0,0){\tiny '+str(x)+'}}',r'\put(3,'+str(c)+r'){\makebox(0,0){\tiny '+str(x)+'}}']
for x,y in br.items():
 g += [r'\put('+f'{8+5*y},{8+5*x}'+r'){\circle{2.4}}',r'\put('+f'{8+5*x},{8+5*y}'+r'){\makebox(0,0){$\times$}}']
g += [r'\end{picture}'];(T/'figures/beach-best-responses.tex').write_text('\n'.join(g))
figs=[f for f in json.loads((T/'figure-provenance.json').read_text())if f.get('source')]
for id,name,question in [('IND-SUPPLY','supply-comparison.tex','PS2-DE-Q4c'),('IND-BEACH','beach-best-responses.tex','PS2-GT-Q3a--b')]:
 fp=T/'figures'/name
 figs.append({'id':id,'authority':'independent native schematic; nonofficial; not a supplied original image','asset':str(fp.relative_to(R)),'question':question,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),'labels':'native LaTeX','placement':'before dependent worked explanation','review':'diagram geometry and numeric best-response coordinates independently checked'})
(T/'figure-provenance.json').write_text(json.dumps(figs,indent=2))
# Exact page-order native reconstruction. Main body consolidates repeated pages;
# this audit companion is not appended to the notes (which would duplicate questions).
def native(text):
 toks={}
 def hold(tex):
  k=f'ZZMATHTOKEN{len(toks)}ZZ';toks[k]=tex;return k
 rules=[
  ('µ =\n(︃\nδ\nδ −1\n)︃\n= 5\n4 = 1.25,',r'\[\mu=\left(\frac\delta{\delta-1}\right)=\frac54=1.25,\]'),
  ('µ =\n(︃\nδ\nδ −1\n)︃\n,',r'\[\mu=\left(\frac\delta{\delta-1}\right),\]'),
  ('µ =\n(︃\n3\n3 −1\n)︃\n= 1.5,',r'\[\mu=\left(\frac3{3-1}\right)=1.5,\]'),
  ('DWL\np∗y∗≃\n(︃1\n2\n)︃(︃σδ\nσ + δ\n)︃\n(µ −1)2',r'\[\frac{DWL}{p^*y^*}\simeq\frac12\frac{\sigma\delta}{\sigma+\delta}(\mu-1)^2\]'),
  ('DWL ≃p∗y∗\n(︃1\n2\n)︃(︃σδ\nσ + δ\n)︃\n(µ −1)2 = 5 × 30\n(︃1\n2\n)︃(︃0.5 × 3\n0.5 + 3\n)︃\n(1.5 −1)2 ≃8',r'\begin{align*}DWL&\simeq p^*y^*\frac12\frac{\sigma\delta}{\sigma+\delta}(\mu-1)^2\\&=5\times30\times\frac12\frac{0.5\times3}{0.5+3}(1.5-1)^2\simeq8\end{align*}'),
  ('CS =\n(︃\n1\nδ −1\n)︃\np∗y∗,',r'\[CS=\left(\frac1{\delta-1}\right)p^*y^*,\]'),
  ('CS =\n(︃1\n4\n)︃\n× 2500 = 625,',r'\[CS=\left(\frac14\right)\times2500=625,\]'),
  ('C(200) = 200 × 10 = 2000,',r'\[C(200)=200\times10=2000,\]'),
  ('R(200) = 200 × 12.50 = 2500,',r'\[R(200)=200\times12.50=2500,\]'),
  ('π = py −c(y) = 10ˆy + T −10ˆy = T = CS(10)',r'\[\pi=py-c(y)=10\hat y+T-10\hat y=T=CS(10)\]'),
  ('π = CS + PS',r'\[\pi=CS+PS\]'),
  ('y = S(p) = spσ,',r'\[y=S(p)=sp^\sigma,\]'),
  ('log(y) = log(s) + σ log(p).',r'\[\log(y)=\log(s)+\sigma\log(p).\]'),
 ]
 for a,b in rules:
  if a in text:text=text.replace(a,hold(b))
 for a,b in [('p∗y∗',r'$p^*y^*$'),('ˆδ',r'$\hat\delta$'),('ˆp',r'$\hat p$'),('µ',r'$\mu$'),('δ',r'$\delta$'),('σ',r'$\sigma$'),('π',r'$\pi$'),('−d',r'$-d$'),('→',r'$\to$'),('↑',r'$\uparrow$'),('↓',r'$\downarrow$'),('=⇒',r'$\Longrightarrow$'),('c′(y)',r"$c'(y)$")]:
  if a in text:text=text.replace(a,hold(b))
 text=prose(text).replace('•',r'\par\noindent$\bullet$ ')
 for k,v in toks.items():text=text.replace(k,v)
 return text
pages=[];chunks=[]
for name,n_expected in [('PS1 solutions.pdf',5),('PS2-1.pdf',4),('Tutorial 3 slides.pdf',44)]:
 doc=fitz.open(S/name);assert len(doc)==n_expected
 for i,pg in enumerate(doc,1):
  raw=pg.get_text();text=raw
  if name.startswith('Tutorial'):
   text=text.rsplit('Imperial Business School',1)[0]
  else:text='\n'.join(text.splitlines()[:-1])
  if name.startswith('Tutorial') and i in [9,14]:
   if i==9:
    text=text[:text.index('Quantity y')]
    text=native(text)+r'\par\input{tutorial/figures/p009.tex}'
   else:text=r'\textbf{(d) Graphically}\par\input{tutorial/figures/p014.tex}'
  elif name.startswith('Tutorial') and i in [20,22,24]:
   text=text[:text.index('Car ins.')];text=native(text)+r'\begin{center}\begin{tabular}{lrr}\toprule &Car ins.&Home ins.\\\midrule Cautious&£100&£80\\Risk-taker&£60&£'+('90' if i==24 else '60')+r'\\\bottomrule\end{tabular}\end{center}'
  elif name.startswith('Tutorial') and i==43:
   text=native(text[:text.index('Group\nChapter')])+r'\begin{center}\begin{tabular}{crcrcrcr}\toprule Group&Chapter&Group&Chapter&Group&Chapter&Group&Chapter\\\midrule A1&7&A9&14&V1&5&V9&12\\A2&11&A10&6&V2&16&V10&15\\A3&9&A11&3&V3&11&V11&1\\A4&15&A12&13&V4&10&V12&4\\A5&6&A13&1&V5&17&V13&10\\A6&5&A14&2&V6&4&V14&8\\A7&12&A15&16&V7&13&V15&8\\A8&3&&&V8&9&&\\\bottomrule\end{tabular}\end{center}'+native(text[text.index('Swap chapters'):])
  else:text=native(text)
  text=text.replace('m.koca@imperial.ac.uk',r'\nolinkurl{m.koca@imperial.ac.uk}')
  sid=('PS1S' if name.startswith('PS1') else 'PS2' if name.startswith('PS2') else 'T3')+f'-p{i:03}'
  chunks.append(r'\clearpage\subsubsection*{Native source page: '+sid+r'}\label{native:'+sid+'}\n'+r'\sourcecite{source/tutorials/2026-10-22_03/'+name+'}{physical p.~'+str(i)+'}\n'+text+'\n')
  role='question or answer; consolidated into paired body'
  if name.startswith('Tutorial') and i in [1,2,3,25,38,39,40,44]:role='title/outline/transition/discussion or announcement; no invented practice answer'
  pages.append({'id':sid,'path':'source/tutorials/2026-10-22_03/'+name,'physical_page':i,'native_block':'native:'+sid,'role':role,'source_text_sha256':hashlib.sha256(raw.encode()).hexdigest(),'visual_review':'all source pages inspected in rendered contact sheets; formula/defect detail inspected separately','main_note':'tutorial/body.tex','native_audit':'tutorial/native-source-pages.tex'})
(T/'native-source-pages.tex').write_text('% Audit companion only: physical source-page order; not appended to paired main notes.\n'+'\n'.join(chunks))
(T/'coverage.json').write_text(json.dumps({'source_pages_total':53,'prior_question_dependency_pages_separate':2,'native_source_page_blocks':len(pages),'pages':pages,'dependency':{'path':'source/tutorials/2026-10-08_01/PS 1.pdf','physical_pages':[1,2],'frozen_snapshot':str(W1/'snapshot/source/tutorials/2026-10-08_01/PS 1.pdf'),'scope':'questions only; not included in the 53 current source pages'}},indent=2))
# Ledger uses the earlier stable PS1 IDs verbatim and creates section-qualified PS2 IDs.
old=json.loads((W1/'tutorial/practice-pairing.json').read_text())['pairs'];pairs=[]
solpages={1:[1,2],2:[2,3,4],3:[4],4:[4,5]};tutorialpages={1:[],2:list(range(4,15)),3:list(range(15,19)),4:list(range(19,25))}
for n in range(1,5):
 x=next(p for p in old if p['id']==f'PS1-Q{n}');x=json.loads(json.dumps(x));x['answer_authority']='official standalone solution; separate tutorial-written and independent checks retained';x['answer_source_locators']=[{'path':'source/tutorials/2026-10-22_03/PS1 solutions.pdf','physical_pages':solpages[n]}]
 if tutorialpages[n]:x['answer_source_locators'].append({'path':'source/tutorials/2026-10-22_03/Tutorial 3 slides.pdf','physical_pages':tutorialpages[n]})
 x['answer_anchor']=f'ans:W3-PS1-Q{n}';x['deferred_crossweek_links']=[];x['official_tex']=f'tutorial/official-PS1-Q{n}.tex';x['crossweek']={'stable_id_unchanged':True,'original_question_week':1,'official_answer_week':3,'prior_answer_authorities':'retain separately from Week 1 body and Week 2 ledger/body','question_deduplication':'one complete question in final PS1 section; append distinct answer authorities'}
 for sp in x.get('subparts',[]):
  sp['deferred_crossweek_links']=[];sp['answer_authority']=x['answer_authority'];sp['answer_source_locators']=x['answer_source_locators'];sp['answer_anchor']=x['answer_anchor']
 pairs.append(x)
for group,n,ps,subs,title in [('DE',1,[1],'abcde','Alternative causal stories'),('DE',2,[1],'','Demand regression'),('DE',3,[1],'','Consultant pricing advice'),('DE',4,[1,2],'abcdef','Supply estimation'),('GT',1,[2,3],'abcd','Restaurant coordination'),('GT',2,[3],'abcde','Group effort'),('GT',3,[3,4],'abcdef','Ice-cream locations')]:
 id=f'PS2-{group}-Q{n}';fp=T/f'question-{id}.tex';auth='supplied tutorial-written answer; standalone official sheet unavailable' if group=='DE' and n==1 else 'independent practice answer; nonofficial; supplied official answer unavailable'
 loc=[{'path':'source/tutorials/2026-10-22_03/Tutorial 3 slides.pdf','physical_pages':[29,31,33,35,37]}]if group=='DE' and n==1 else []
 pairs.append({'id':id,'problem_id':id,'heading':title,'complete_question':fp.read_text(),'question_tex':f'tutorial/{fp.name}','question_source_locators':[{'path':'source/tutorials/2026-10-22_03/PS2-1.pdf','physical_pages':ps,'section':1 if group=='DE' else 2,'question':n}],'subpart_ids':[id+s for s in subs]or[id],'answer_authority':auth,'answer_source_locators':loc,'answer_anchor':'ans:'+id,'authority_gap':True,'answer_file':'tutorial/body.tex'})
(T/'practice-pairing.json').write_text(json.dumps({'version':1,'scope':'Week 3 plus authorised original PS1 question dependency','pairs':pairs,'counts':{'whole_question_pairs':11,'PS1_pairs':4,'PS2_pairs':7,'PS1_stable_subpart_or_unsplit_ids':12,'PS2_subpart_or_unsplit_ids':28,'supplied_PS1_official_whole_answers':4,'PS2_tutorial_answer_questions':1,'PS2_independent_answer_questions':6}},indent=2))
(T/'question-ledger.json').write_text(json.dumps([{'id':sid,'problem_id':p['id'],'heading':p['heading'],'complete_question':p['complete_question'],'question_source_locators':p['question_source_locators'],'answer_authority':p['answer_authority'],'answer_source_locators':p['answer_source_locators'],'answer_anchor':p['answer_anchor']}for p in pairs for sid in p['subpart_ids']],indent=2))
assembly={'component':'tutorial/body.tex','audit_companion':'tutorial/native-source-pages.tex','date':'2026-10-22','date_authority':'provisional event folder; source month only','packages':['amsmath','amssymb','graphicx','array','booktabs','needspace','xurl','fontspec','upquote','hyperref','url','geometry'],'wrapper_requirements':['24mm margins; parindent=0','fontspec Unicode text and upquote; Nimbus Sans for figure labels','url with obeyspaces option BEFORE hyperref, then xurl','sourcecite and sourceinfo switch by edition','resolve all tutorial/... inputs from run root','parent owns dated top-level section/TOC and final six PDFs'],'dependencies':json.loads((T/'dependencies.json').read_text()),'mega_assembly':{'one_PS1_section':True,'ordered_problem_ids':[f'PS1-Q{n}'for n in range(1,5)],'canonical_questions':{f'PS1-Q{n}':f'tutorial/question-PS1-Q{n}.tex'for n in range(1,5)},'official_answers':{f'PS1-Q{n}':f'tutorial/official-PS1-Q{n}.tex'for n in range(1,5)},'order_per_problem':['complete original question ONCE','Week 3 actual official standalone answer','distinct Week 1 tutorial-written/independent authority','distinct Week 2 tutorial-written authority where available','Week 3 tutorial-written answer and independent checks'],'retain_prior_blocks':{'Week1':'PS1-Q1--Q4 answers; also T1-EX1 remains a separate tutorial extra','Week2':'PS1-Q1a--d and PS1-Q2a answer blocks; preserve T2 chart/causal discussions separately'},'dedup_rule':'Remove repeated original PS1 question blocks only. Do not discard, upgrade or silently combine differing answer authorities. Use per-problem semantic blocks rather than concatenate week bodies. Stable IDs PS1-Q1a--d, PS1-Q2a--d, PS1-Q3, PS1-Q4a--c remain unchanged. Prefix duplicate TeX occurrence labels by authority/week, not ledger IDs.','crossweek_question_source':'source/tutorials/2026-10-08_01/PS 1.pdf','crossweek_official_source':'source/tutorials/2026-10-22_03/PS1 solutions.pdf','closed_prior_deferred_link':'authorised and read in Week 3; PS1 official gap closed, prior files untouched'},'counts':{'current_source_pages':53,'prior_PS1_dependency_pages':2,'pairs':11,'subpart_or_unsplit_ids':40},'validation':'tutorial/verification-results.json','no_top_level_section':True}
(T/'assembly-ledger.json').write_text(json.dumps(assembly,indent=2))
gaps=[{'id':'DATE-T3','severity':'review','detail':'22 October 2026 is provisional folder date, sources say October only.'},{'id':'PS1-Q1-MODEL','severity':'essential maths','detail':'constant MC conflicts with upward supply in (d); supplied DWL approximation is not exact coherent cost-model calculation','locators':['PS1 solutions.pdf physical p2','prior original PS1 physical p1']},{'id':'PS1-Q4c-160','severity':'source error','detail':'Official cautious bundle £160 is wrong; components total £180, matching Tutorial 3 p24; retain original and separate correction.'},{'id':'PS2-OFFICIAL','severity':'authority gap','detail':'No standalone PS2 official solutions supplied. Tutorial 3 only answers Demand Estimation Q1. Remaining six whole questions have independent nonofficial practice answers; gap remains.'},{'id':'PS2-REGRESSION','severity':'essential maths','detail':'DE Q2/Q3 say regress price on quantity; Q4(b) also asks coefficient on price in that regression. Preserve wording, distinguish inverse slope and correctly oriented elasticity, avoid unconditional bias/price advice.'},{'id':'PS2-BEACH-SCALE','severity':'ambiguity','detail':'11 discrete consumers and total length 11 do not fix endpoint spacing. State distance scale explicitly; no effect on optimal locations.'}]
(T/'review-gaps.json').write_text(json.dumps({'gaps':gaps,'figure_ledger':'tutorial/figure-provenance.json','human_review':'parent final-PDF page mapping and six-edition review required; local validation is not final master verification'},indent=2))
print('Ledgers: 53 current pages + 2 prior dependency pages; 11 pairs; 40 stable subpart/unsplit IDs')
print('Calendar:',{d:datetime.date.fromisoformat(d).strftime('%A')for d in ['2026-11-17','2026-11-19','2026-11-20','2026-10-28']})
