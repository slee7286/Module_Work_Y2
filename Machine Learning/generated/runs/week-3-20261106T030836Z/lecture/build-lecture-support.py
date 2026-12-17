"""Run-local artwork extraction and complete source accounting; no supplied code executes."""
from pathlib import Path
import json, hashlib
import pymupdf
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'lecture'
(OUT/'figures').mkdir(exist_ok=True)
rel='source/lectures/2026-10-19_03/'
# Normalised PDF rectangles: artwork only, excluding slide titles, footers and prose.
figspec=[
 ('housing',7,(.21,.12,.84,.88)),
 ('answer-1nn',14,(.16,.22,.77,.91)),
 ('answer-2nn',15,(.16,.22,.77,.91)),
 ('answer-5nn',16,(.16,.22,.77,.91)),
 ('under-overfit',27,(.11,.19,.88,.84)),
 ('cross-validation',35,(.20,.15,.94,.78)),
 ('bias-variance',42,(.20,.15,.81,.87)),
 ('dartboards',43,(.10,.20,.96,.84)),
 ('ltcm',51,(.21,.17,.80,.89)),
 ('close-neighbours',63,(.11,.20,.88,.73)),
 ('dimension-grid',64,(.12,.19,.94,.79)),
 ('james-stein-mc',81,(.28,.23,.78,.87)),
]
doc=pymupdf.open(ROOT/'snapshot'/rel/'lecture2b_sol.pdf')
figures=[]
for name,page,box in figspec:
 p=doc[page-1]; r=p.rect
 rect=pymupdf.Rect(box[0]*r.width,box[1]*r.height,box[2]*r.width,box[3]*r.height)
 target=OUT/'figures'/f'{name}.png'
 p.get_pixmap(matrix=pymupdf.Matrix(3,3),clip=rect,alpha=False).save(target)
 figures.append(dict(asset='lecture/figures/'+target.name,source=rel+'lecture2b_sol.pdf',page=page,normalised_crop=list(box),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),method='original PDF artwork crop rendered at 3x; not a whole-page screenshot',review='original page inspected visually; crop montage inspected separately'))
# Original deck page to topic. Solution deck inserts pages 14--16.
ranges=[(1,5,'lec:knn'),(6,16,'lec:knn'),(17,25,'lec:risk'),(26,30,'lec:split'),(31,37,'lec:cv'),(38,41,'lec:bv'),(42,53,'lec:connections'),(54,57,'lec:asymptotics'),(58,63,'lec:dimension'),(64,85,'lec:appendix')]
slides=[]
for fn,count in [('lecture2b.pdf',85),('lecture2b_sol.pdf',88)]:
 pages=json.loads((ROOT/'extracted'/f'{fn}.json').read_text())
 for obj in pages:
  p=obj['page']; txt=obj['text']; base=p if fn=='lecture2b.pdf' or p<=13 else (13 if p<=16 else p-3)
  section=next(s for lo,hi,s in ranges if lo<=base<=hi)
  if txt.strip()=='Notes': disposition='omitted_blank_notes_page'
  elif '\nOutline\n' in txt: disposition='consolidated_navigation'
  elif '\nLecture Plan\n' in txt: disposition='omitted_administrative_schedule'
  elif 'How do you know' in txt or 'Now you know' in txt: disposition='omitted_decorative_interstitial'
  elif base in (47,82,83): disposition='teaching_principle_retained_incidental_visual_omitted'
  elif base in (8,9,10): disposition='consolidated_housing_neighbourhood_overlay'
  else: disposition='synthesised_with_native_mathematics_and_relevant_artwork'
  if fn=='lecture2b.pdf' and base==22: disposition='empty_solution_placeholder_replaced_by_official_solution_pdf_p25'
  if fn=='lecture2b_sol.pdf' and p in (14,15,16): disposition='official_solution_artwork_and_native_answer'
  slides.append(dict(source=rel+fn,page=p,section=section,disposition=disposition,title=' / '.join(txt.splitlines()[:3]),non_examinable=(base>=64)))
# Each line belongs to exactly one range; incidental chatter inside useful ranges is compressed.
trspec={
 'lecture_transcript_1.txt':[(1,11,None,'omitted_prelecture_chatter'),(12,80,'lec:knn','housing_and_algorithm'),(81,268,'lec:knn','regression_exercise_and_ties'),(269,338,'lec:knn','capacity_and_parameter_types'),(339,394,'lec:risk','empirical_distribution'),(395,548,'lec:risk','training_test_exercise'),(549,698,'lec:risk','noise_overfitting_generalisation_gap'),(699,705,None,'omitted_delivery_chatter'),(706,780,'lec:split','independence_and_selection'),(781,832,'lec:split','three_way_split_and_allocations'),(833,896,'lec:cv','fold_algorithm'),(897,1012,'lec:cv','spoken_exercise_answer'),(1013,1038,'lec:cv','loss_choice_qualification_credit_example'),(1039,1069,'lec:risk','exercise_clarifications_fragmentary_repetition'),(1070,1098,'lec:cv','spoken_answer_completion'),(1099,1143,None,'omitted_break_chatter_and_fragmentary_repetition'),(1144,1242,'lec:bv','decomposition_and_shrinkage_intuition'),(1243,1264,'lec:bv','dartboard_classifications'),(1265,1358,'lec:connections','econometrics_df_and_distribution_qualification'),(1359,1572,'lec:connections','finance_leakage_survivorship_feedback_and_lottery'),(1573,1682,'lec:connections','alexnet_and_evaluation'),(1683,1732,'lec:asymptotics','stone_sequence_examples'),(1733,1750,'lec:asymptotics','one_nn_bound'),(1751,1808,'lec:dimension','high_dimension_and_exponential_decay'),(1809,1882,'lec:dimension','matching_example_principle_only_video_advert_and_biography_omitted'),(1883,1907,None,'omitted_next_week_admin_and_postlecture_chatter')],
 'lecture_transcript_2.txt':[(1,37,None,'omitted_prelecture_chatter'),(38,128,'lec:knn','housing_and_algorithm'),(129,302,'lec:knn','exercise_solutions_and_ties'),(303,434,'lec:knn','capacity_credit_ranges_vc_intuition'),(435,542,'lec:risk','empirical_distribution_die_example'),(543,754,'lec:risk','training_test_exercise'),(755,759,None,'omitted_future_problem_set_admin'),(760,950,'lec:risk','noise_capacity_under_overfit'),(951,1011,None,'omitted_break_and_canvas_admin'),(1012,1142,'lec:split','sample_split_selection_competitions_and_uncertainty'),(1143,1190,'lec:split','three_way_split_allocations'),(1191,1246,'lec:cv','fold_algorithm'),(1247,1338,'lec:cv','spoken_exercise_solutions'),(1339,1400,'lec:bv','decomposition_study_grade_example'),(1401,1440,'lec:bv','capacity_curve_and_dartboards'),(1441,1460,'lec:connections','econometrics'),(1461,1634,'lec:connections','finance_leakage_survivorship_shocks_feedback_lottery'),(1635,1710,'lec:connections','alexnet_gpu_and_evaluation'),(1711,1736,'lec:asymptotics','stone'),(1737,1754,'lec:asymptotics','one_nn_bound'),(1755,1797,'lec:dimension','proximity_and_grid_cells')]
}
transcripts=[]
for fn,entries in trspec.items():
 transcripts.append(dict(source=rel+fn,total_lines=len((ROOT/'snapshot'/rel/fn).read_text().splitlines()),ranges=[dict(start=a,end=b,section=s,disposition=d) for a,b,s,d in entries]))
manifest=[v for v in json.loads((ROOT/'source-manifest.json').read_text()) if v['component']=='lecture']
coverage=dict(scope='Week 3 Lecture 3 Supervised Learning II only; not tutorial; complete input read',source_files=manifest,slides=slides,transcripts=transcripts,figures=figures,questions=[dict(question='regression curves',source=rel+'lecture2b.pdf',pages=[13],answer_source=rel+'lecture2b_sol.pdf',answer_pages=[14,15,16],authority='official written plots; native descriptions added'),dict(question='training versus test',source=rel+'lecture2b.pdf',pages=[21],answer_source=rel+'lecture2b_sol.pdf',answer_pages=[25],authority='official written solution; exact fraction added'),dict(question='five-fold CV',source=rel+'lecture2b.pdf',pages=[35],answer_source=rel+'lecture_transcript_1.txt',answer_lines=[[954,1010],[1070,1098]],authority='provided spoken answer; average completed independently'),dict(question='OLS bias and variance',source=rel+'lecture2b.pdf',pages=[68],answer_source=rel+'lecture2b.pdf',answer_pages=[69,70],authority='official written answer; conditional step expanded')],limits=['Ledger completeness is source accounting, not an automatic semantic proof of every useful fact.','Final compilation and PDF visual/layout checks owned by parent.'])
(OUT/'coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
# Assemble once; editable sections remain available separately.
body=OUT/'body.tex'
t=body.read_text()
if '\\label{lec:split}' not in t:
 body.write_text(t+'\n'+(OUT/'selection.tex').read_text()+'\n'+(OUT/'connections.tex').read_text()+'\n'+(OUT/'appendix.tex').read_text())
print(json.dumps(dict(slides=len(slides),transcript_lines=sum(t['total_lines'] for t in transcripts),figures=len(figures))))
