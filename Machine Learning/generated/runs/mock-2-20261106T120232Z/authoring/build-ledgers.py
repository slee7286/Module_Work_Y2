"""Build bounded source/pairing ledgers; reads frozen sources only."""
from pathlib import Path
import json,re,hashlib
A=Path(__file__).resolve().parent; R=A.parent
body=(A/'body.tex').read_text()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda n,d:(A/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
qs=json.loads((R/'extracted/mock2.pdf.json').read_text())
ss=json.loads((R/'extracted/mock2_solution.pdf.json').read_text())
ids={1:['1','2','3','4(a)','4(b)','4(c)','4(d)','4(e)','5(a)','5(b)','5(c)','5(d)'],2:[str(i) for i in range(1,8)],3:[str(i) for i in range(1,9)]}
marks={1:[4,3,4,3,1,6,6,3,4,4,3,4],2:[4,4,3,5,10,4,5],3:[1,1,1,3,2,4,4,4]}
answer_pages={1:[[2],[2],[2],[2],[2],[2,3],[3],[3],[3],[3,4],[4],[4]],2:[[5]]*7,3:[[6]]*7+[[6,7]]}
pairs=[]; obligations=[]
for k in range(1,4):
    qstart=body.index('\\subsection{Problem '+str(k)+':')
    astart=body.index('\\subsubsection{Problem '+str(k)+' --- supplied official solution}')
    send=body.index('\\subsubsection{Problem '+str(k)+' --- independent supplementary explanation}')
    q=body[qstart:astart].strip(); ans=body[astart:send].strip()
    pages=sorted(set(p for pp in answer_pages[k] for p in pp))
    pairs.append({'id':f'mock2-p{k}','heading':['Supervised learning','Optimisation','Coding'][k-1],'complete_question':q,'supplied_answer':ans,'authority':'supplied official solution; supplementary material separately labelled','source_locators':{'question':{'path':'source/exams/mock2.pdf','physical_pages':[k+1]},'answer':{'path':'source/exams/mock2_solution.pdf','physical_pages':pages}},'question_label':f'mock2:p{k}-question','answer_label':f'mock2:p{k}-answer','subparts':ids[k],'question_sha256':hashlib.sha256(q.encode()).hexdigest(),'answer_sha256':hashlib.sha256(ans.encode()).hexdigest()})
    for sub,mark,ap in zip(ids[k],marks[k],answer_pages[k]):
        obligations.append({'id':f'P{k}.{sub}','pair_id':f'mock2-p{k}','marks':mark,'question_source':{'path':'source/exams/mock2.pdf','physical_page':k+1},'answer_source':{'path':'source/exams/mock2_solution.pdf','physical_pages':ap},'complete_question_in_pair':True,'supplied_answer_retained':True,'independent_explanation_separate':True})
write('practice-pairing.json',{'schema_version':1,'pairing_unit':'complete original problem, including every sub-question, followed immediately by its supplied official solution','pairs':pairs,'pair_count':len(pairs),'leaf_obligation_count':len(obligations)})
page_descriptions={('mock2.pdf',1):'Cover, instructions, 100-point allocation, integral marking rule and no-calculator rule',('mock2.pdf',2):'Complete Problem 1: model, units, data, all 12 leaf questions',('mock2.pdf',3):'Complete Problem 2: constrained domain and all 7 questions',('mock2.pdf',4):'Complete Problem 3: 11 exact code lines, three output lines, 8 questions and end marker',('mock2_solution.pdf',1):'Cover title, practice status and authorship in optional source information',('mock2_solution.pdf',2):'P1.1--3, P1.4(a)--(b), first part of P1.4(c)',('mock2_solution.pdf',3):'P1.4(c) continuation, P1.4(d)--(e), P1.5(a) and start of P1.5(b)',('mock2_solution.pdf',4):'P1.5(b) continuation, P1.5(c)--(d), complete table and trade-off discussion',('mock2_solution.pdf',5):'All P2 solutions 1--7',('mock2_solution.pdf',6):'P3 solutions 1--7 and first part of solution 8',('mock2_solution.pdf',7):'P3.8 final correction code, equivalent mean and decimal approximation'}
page_records=[]
for f,data in [('mock2.pdf',qs),('mock2_solution.pdf',ss)]:
    for page in data:
        p=page['page'];page_records.append({'source_path':'source/exams/'+f,'physical_page':p,'text_read':True,'json_read':True,'render_inspected':True,'content':page_descriptions[f,p],'body_target':'Practice instructions' if p==1 else ('mock2:p'+str(p-1)+'-question' if f=='mock2.pdf' else 'supplied official solution blocks'),'native_reproduction':True,'genuine_teaching_artwork':False,'omissions':['Decorative institutional logo','Repeated running footer/page furniture'] if p==1 else ['Repeated running footer/page furniture'],'render':'source-renders/'+f[:-4]+'/p'+str(p).zfill(3)+'.png'})
write('coverage.json',{'schema_version':1,'scope':'Mock Midterm 2 only; no Week 5 or other mock exams','source_page_count':len(page_records),'source_pages':page_records,'practice_problem_count':3,'leaf_obligation_count':len(obligations),'obligations':obligations,'mark_total':sum(sum(v) for v in marks.values()),'figures':[],'figure_decision':'No original teaching diagrams, plots, photographs or raster equation/code options: all teaching text, mathematics, tables and code are native. Decorative logos omitted. Contact sheets are inspection artefacts, never included in body.tex.','date':'2025/2026 source edition; no verified teaching date printed','native_transcription_policy':'Complete content retained; typography, hyphenation and British spelling normalised; no original TeX available.'})
text=qs[3]['text'];lines=text.splitlines(); code=[]
for n in range(1,12):
    i=lines.index(str(n));code.append(lines[i+1])
code='\n'.join(code)+'\n'
output='Monte Carlo result: 0.0417...\nOption 1: 0.041666...\nOption 2: 0.083333...\n'
correction='result = np.sum(Y[mask]) / np.sum(mask)\n'
(A/'supplied-code.txt').write_text(code)
(A/'supplied-correction.txt').write_text(correction)
write('source-code.json',{'schema_version':1,'policy':'Transcribed only. Neither supplied code nor corrected supplied code was executed. No original .py bytes or line-ending metadata exist in supplied corpus; hashes refer to the canonical UTF-8 LF transcription, not original programming-source bytes.','blocks':[{'id':'mock2-code','source_path':'source/exams/mock2.pdf','physical_page':4,'language':'python','canonical_text':code,'line_count':11,'sha256':hashlib.sha256(code.encode()).hexdigest(),'source_pdf_sha256':sha(R/'snapshot/source/exams/mock2.pdf'),'visual_checked':True,'rendered_output':output,'executed':False},{'id':'mock2-correction','source_path':'source/exams/mock2_solution.pdf','physical_page':7,'language':'python','canonical_text':correction,'line_count':1,'sha256':hashlib.sha256(correction.encode()).hexdigest(),'source_pdf_sha256':sha(R/'snapshot/source/exams/mock2_solution.pdf'),'visual_checked':True,'equivalent_expression':'np.mean(Y[mask])','executed':False}]})
gaps=[
 {'id':'loss-units','severity':'mathematical qualification','source_path':'source/exams/mock2_solution.pdf','physical_pages':[2],'issue':'Per-loaf monetary coefficients used with response units of 100 loaves. Actual dollar loss is 100 times displayed loss; same optimum.','resolution':'Official expression retained; visible independent units caveat.'},
 {'id':'cv-interpretation','severity':'interpretative qualification','source_path':'source/exams/mock2_solution.pdf','physical_pages':[3],'issue':'CV below the noise floor does not establish that the model implies excessive noise. The expected-risk floor does not apply to every realised CV sample.','resolution':'Official text retained; visible independent correction distinguishes realised CV and expected fresh-response risk, and fixed versus random design.'},
 {'id':'coarse-rounding','severity':'minor numeric precision','source_path':'source/exams/mock2_solution.pdf','physical_pages':[4],'issue':'49/900 displayed as approximately 0.054 is coarse rounding, not a changed optimum.','resolution':'Official table retained, exact fractions and 1.3877778 supplied independently.'},
 {'id':'active-vs-multiplier','severity':'mathematical qualification','source_path':'source/exams/mock2_solution.pdf','physical_pages':[5],'issue':'Zero multiplier does not imply inactive constraint in general.','resolution':'Official case wording retained and explained; all KKT solutions independently checked.'},
 {'id':'normal-demand','severity':'modelling assumption','source_path':'source/exams/mock2.pdf','physical_pages':[2],'issue':'Gaussian demand permits negative values; no non-negative/integer action restriction specified.','resolution':'Unrestricted official answer retained; alternative restriction explicitly supplementary.'},
 {'id':'empty-conditioning-event','severity':'implementation qualification','source_path':'source/exams/mock2_solution.pdf','physical_pages':[7],'issue':'Supplied corrected ratio undefined if no masked samples.','resolution':'Visible supplementary positive-denominator condition and exact event probability.'},
 {'id':'seed-output','severity':'execution boundary','source_path':'source/exams/mock2.pdf','physical_pages':[4],'issue':'Supplied NumPy output is not independently reproduced, because supplied teaching code must not execute.','resolution':'Retained as supplied output; independent analytic fractions and independently authored standard-library simulation checked.'},
 {'id':'final-integration','severity':'parent verification pending','source_path':'source/exams/mock2.pdf','physical_pages':[1,2,3,4],'issue':'Parent owns final clean/full PDFs, physical-page mappings and final all-page visual review.','resolution':'Local builds and local exact PDF code extraction checks provided; no claim of final integration review.'}]
for g in gaps:g['visible_in_both_editions']=g['id'] not in ['seed-output','final-integration'];g['final_pdf_physical_pages']=None
write('review-gaps.json',{'missing_official_answers':[],'missing_source_pages':[],'items':gaps,'final_page_mapping_owner':'parent','read_only_style_reference':'week-4-20261106T104612Z; not used as course evidence'})
print(json.dumps({'source_pages':len(page_records),'pairs':len(pairs),'leaf_obligations':len(obligations),'marks':sum(sum(v) for v in marks.values()),'supplied_code_lines':12}))
