from pathlib import Path
import json,hashlib,re
import pymupdf as fitz
T=Path(__file__).resolve().parent;R=T.parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
q=json.loads((T/'question-ledger.json').read_text())['questions']
authorities=[]
for item in q:
    for unit in item['units']:
        if item['id'].startswith('PS3'):
            kind='independent practice answer only';loc='PS3.pdf physical p. '+str(item['source_pages'][0]);gap='No supplied standalone or tutorial PS3 answer in authorised corpus'
        elif unit=='PS2-GT-Q1b':
            kind='independent best-response explanation from supplied matrix';loc='Tutorial 4 slides physical pp.34,36';gap='No explicit supplied prose answer for b; supplied matrix retained and reasoning labelled independent'
        else:
            kind='supplied tutorial-written answer plus independent check';gap=None
            loc={'PS2-DE-Q2':'5 (recap 7--14)','PS2-DE-Q3':'17--18','PS2-DE-Q4a':'21','PS2-DE-Q4b':'23','PS2-DE-Q4c':'25','PS2-DE-Q4d':'27','PS2-DE-Q4e':'29','PS2-DE-Q4f':'31','PS2-GT-Q1a':'36 matrix','PS2-GT-Q1c':'36','PS2-GT-Q1d':'38--39'}[unit]
            loc='Tutorial 4 slides physical p. '+loc
        authorities.append({'stable_unit_id':unit,'authority':kind,'exact_source_locator':loc,'official_answer_gap':gap,'answer_file':item['answer']})
(T/'answer-authority.json').write_text(json.dumps({'units':authorities,'counts':{'units':23,'supplied_explicit_answer_units':11,'matrix_supported_independent_explanation_units':1,'PS3_independent_only_units':11}},indent=2))
fig=json.loads((T/'figure-provenance.json').read_text())
fig.append({'id':'W4-PS3-Q3a-independent-graph','native_asset':'tutorial/figures/bertrand-best-responses.tex','sha256':sha(T/'figures/bertrand-best-responses.tex'),'classification':'Independently authored mathematical answer to the explicit graph request, NOT replacement/source artwork','provenance':'Derived from PS3 Q3a with the positive continuous-price and equal-tie-splitting assumptions stated in answer-PS3-Q3.tex','not_a_source_figure':True})
(T/'figure-ledger.json').write_text(json.dumps({'figures':fig,'counts':{'original_source_vector_figures':5,'independent_required_answer_graph':1,'screenshots_of_text_in_notes':0,'raster_images_in_notes':0},'omissions':[{'pages':[26,27],'reason':'Same wheat-market diagram retained once from source p25; each unique explanatory answer retained.'},{'pages':[36,38,39],'reason':'Repeated payoff matrix reproduced once as a native selectable table, with all distinct pure/mixed-answer reasoning retained.'}]},indent=2))
cleanmap={x['id']:x['physical_question_pages'][0] for x in json.loads((T/'page-map-clean.json').read_text())}
fullmap={x['id']:x['physical_question_pages'][0] for x in json.loads((T/'page-map-full.json').read_text())}
issues=[
 {'id':'G-PS3-official','severity':'missing supplied-answer authority','source':'PS3.pdf physical pp1--2; Tutorial 4 slides pp1--42','ids':['PS3-Q1','PS3-Q2','PS3-Q3'],'clean_pages':[cleanmap[x] for x in ['PS3-Q1','PS3-Q2','PS3-Q3']],'full_pages':[fullmap[x] for x in ['PS3-Q1','PS3-Q2','PS3-Q3']],'finding':'No official PS3 answers in authorised corpus; all 3 questions / 11 subparts independently answered and visibly labelled nonofficial.','decision':'Official-source gap remains open. Do not read a later tutorial without permission.'},
 {'id':'G-date','severity':'date authority','source':'tutorial cover physical p1 vs event-folder name; PS3 cover p1','clean_pages':[1,2],'full_pages':[1,2],'finding':'29 October is provisional event-folder day; slides state October 2026 only. PS3 states November 2026.','decision':'Provisional date visible; source-date mismatch documented full-only. No date inferred from problem-set numbering.'},
 {'id':'E-regression','severity':'consequential source wording/model assumption','source':'Tutorial 4 slides physical pp4,16,22; equations pp7,10,19','clean_pages':[3,4,5,6,7,8],'full_pages':[3,4,5,6,7,8,9],'finding':'Price-on-quantity wording is not the quantity-on-price elasticity equation, and Q4b asks for a coefficient on price despite specifying the inverse regression. Bias signs require the maintained shock assumptions.','decision':'Original wording preserved; separately labelled corrections and shock restrictions visible in both editions.'},
 {'id':'E-cost-elasticity','severity':'mathematical source label error','source':'Tutorial 4 slides physical p7','clean_pages':[3],'full_pages':[3],'finding':'For c(y)=C y^theta, theta is total-cost elasticity; marginal-cost elasticity is theta-1.','decision':'Complete displayed formulas retained. Correct statement visible clean; original erroneous label and explanation retained full-only.'},
 {'id':'M-Bertrand-convex','severity':'model incompleteness / nonuniqueness','source':'PS3 physical p2 Q3a,d','clean_pages':[13,14,15],'full_pages':[15,16,17],'finding':'Tie-breaking missing; continuous best responses can be empty; with c(q)=q^2 equal-split pure price equilibria form an interval, so entry-deterrence value is selection-dependent.','decision':'Equal split and no rationing stated. Exact correspondence and equilibrium interval proved; MC-pricing bribe shown only as an explicit conditional benchmark.'}
]
(T/'review-queue.json').write_text(json.dumps({'issues':issues,'review_format':{'File':'edition actually reviewed','Page':'physical page, cover=1; all allowed','Suggested change':'ordinary human sentence'},'parent_final_review_required':True},indent=2))
(T/'review-gaps.json').write_text(json.dumps({'official_PS3_gap':{'question_groups':3,'subparts':11},'unread_current_pages':0,'missing_original_questions':0,'missing_supplied_answer_content':0,'source_date_day_provisional':True,'model_assumptions_and_errors':issues[2:],'future_sources_accessed':False},indent=2))
review={'scope':'All 44 source pages visually classified in eight contact sheets; PS3 original pages additionally inspected at full resolution. All 15 clean and 17 full local PDF pages visually reviewed via final contact sheets; figures, tables and final pages checked. Source questions and compiled selectable text additionally verified programmatically.','source_sheets':[f'tutorial/source-contact-{i}.jpg' for i in range(1,9)],'clean_sheets':[f'tutorial/layout-clean-{i}.jpg' for i in range(1,5)],'full_sheets':[f'tutorial/layout-full-{i}.jpg' for i in range(1,6)],'findings':['No clipping, overlapped labels or missing text seen; original plots precede dependent explanation.','Question blocks remain complete and immediately precede their answer authority; long answers continue across pages.','Zero overfull, underfull, missing-character and font-fallback warnings in final local clean/full logs.','Some local audit pages have generous whitespace due to complete-question group page breaks. Parent master layout must be independently reviewed after integration.','The local audit wrapper intentionally has no parent section, so subsection numbering begins 0.1; final wrapper must supply its own top-level section.'],'pdf_hashes':{e:sha(T/f'audit-{e}.pdf') for e in ['clean','full']}}
(T/'visual-review.json').write_text(json.dumps(review,indent=2))
# Hash the exact source and preference dependencies without accessing any later week.
cov=json.loads((T/'coverage.json').read_text())
for row in cov['pages']:
    d=fitz.open(R/'snapshot'/row['source']);row['source_page_text_sha256']=hashlib.sha256(d[row['physical_page']-1].get_text().encode()).hexdigest()
(T/'source-page-ledger.json').write_text(json.dumps(cov,indent=2))
manifest={'component':'tutorial/body.tex','status':'authored-and-locally-verified; final six-PDF integration belongs to parent','counts':{'current_source_pages':44,'question_groups':7,'question_units':23,'PS3_groups':3,'PS3_subparts':11,'supplied_tutorial_groups':4,'prior_week_repeated_groups':4,'original_source_figures':5,'independent_answer_graphs':1,'clean_audit_pages':15,'full_audit_pages':17,'question_fidelity_audit_pages':7},'checks':json.loads((T/'verification-results.json').read_text())['total'],'body_sha256':sha(T/'body.tex'),'preference_dependencies':[{'path':str(p),'sha256':sha(p)} for p in [R/'preferences-snapshot.json',*sorted((R/'authoring-contract').glob('*'))]],'output_pdfs':{e:{'path':f'tutorial/audit-{e}.pdf','sha256':sha(T/f'audit-{e}.pdf')} for e in ['clean','full']},'writes':'tutorial/ only','model_endpoints_used':0,'later_week_sources_accessed':0}
(T/'manifest.json').write_text(json.dumps(manifest,indent=2))
for p in T.glob('question-diff-*.txt'):p.unlink()
print('Final authority, figure, source-page, review, gap and manifest ledgers authored.')
