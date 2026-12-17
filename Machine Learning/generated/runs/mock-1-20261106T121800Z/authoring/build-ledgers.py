"""Construct explicit coverage/pairing metadata from frozen native body."""
from pathlib import Path
import re,json,hashlib
A=Path(__file__).resolve().parent; R=A.parent
body=(A/'body.tex').read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
def dump(name,obj):(A/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
parts=[['1','2','3(a)','3(b)','4(a)','4(b)','5(a)','5(b)','5(c)','5(d)','5(e)','6'],[str(i) for i in range(1,8)],[str(i) for i in range(1,9)]]
marks=[[2,5,3,5,3,5,2,1,5,6,3,5],[4,4,3,5,10,4,5],[1,2,3,2,2,6,2,2]]
meanings=[['Conditional-distribution equation','Feature choice with sufficiency and dimension','Loss matrix','Cost-sensitive threshold','Bayes classifier','Bayes risk and antiderivatives','1-NN rule','Training error','Exact test error','All six leave-one-out predictions','Asymptotic upper bound','Training/test distinction'],['Convexity','Slater and strong duality','Lagrangian','All KKT conditions','All KKT solutions and derivations','Optimality and value','Multiplier interpretation'],['Dimension','Coordinate mean and estimator','Shrinkage factor','Returned risks','Replication average','Seed bug','Supplied correction excerpt','Expected risk comparison']]
pairs=[]; obligations=[]
for k in range(1,4):
    block=body.split('\\label{mock1-p'+str(k)+'}',1)[1]
    if k<3:block=block.split('\\subsection{Problem '+str(k+1)+':',1)[0]
    q,rest=block.split('\\subsubsection*{Complete supplied official solution: Problem '+str(k)+'}',1)
    q=q.split('\\subsubsection*{Complete original question}',1)[1].strip()
    answer,supp=re.split(r'\\subsubsection\*\{Independent supplementary[^\n]+\}',rest,maxsplit=1)
    qloc={'path':'source/exams/mock1.pdf','physical_pages':[k+1]}
    sloc={'path':'source/exams/mock1_solution.pdf','physical_pages':([2,3,4] if k==1 else [k+3])}
    obs=[]
    for part,points,meaning in zip(parts[k-1],marks[k-1],meanings[k-1]):
        sp=(2 if parts[0].index(part)<5 else (4 if part=='6' else 3)) if k==1 else k+3
        ob={'id':f'mock1-p{k}-{part}','part':part,'points':points,'obligation':meaning,'question_source':qloc,'solution_source':{'path':sloc['path'],'physical_pages':[sp]},'complete_question':True,'complete_supplied_answer':True,'body_anchor':f'mock1-p{k}','authority':'supplied official solution','status':'covered'}
        obs.append(ob);obligations.append(ob)
    pairs.append({'id':f'mock1-p{k}','heading':re.search(r'\\subsection\{(Problem '+str(k)+r':[^\n]+)\}',body).group(1),'complete_question':True,'question_latex':q,'answer_latex':answer.strip(),'question_sha256':sha(q),'answer_sha256':sha(answer.strip()),'answer_authority':'supplied official solution','question_source':qloc,'solution_source':sloc,'subparts':obs,'supplement_authority':'independent supplementary explanation','sequence':'complete question, complete official answer, independent supplement, next problem'})
dump('practice-pairing.json',{'version':1,'pairs':pairs,'pair_count':len(pairs),'subpart_count':len(obligations)})
pages=[]
for name,count in [('mock1.pdf',4),('mock1_solution.pdf',6)]:
    for page in range(1,count+1):
        obs=[o['id'] for o in obligations if page in o['question_source' if name=='mock1.pdf' else 'solution_source']['physical_pages'] and o['question_source' if name=='mock1.pdf' else 'solution_source']['path'].endswith('/'+name)]
        pages.append({'source':'source/exams/'+name,'physical_page':page,'inspected_text':True,'inspected_render':True,'status':'covered','body_anchor':'mock1-instructions' if page==1 else ('mock1-p'+str(page-1) if name=='mock1.pdf' else ('mock1-p1' if page<5 else 'mock1-p'+str(page-3))),'obligations':obs,'role':'cover/instructions/authority' if page==1 else 'question' if name=='mock1.pdf' else 'supplied official answer','omissions':['decorative institutional logo and repeated running footer only']})
dump('coverage.json',{'version':1,'source_physical_page_count':len(pages),'source_files':2,'problem_count':len(pairs),'subpart_count':len(obligations),'total_points':sum(map(sum,marks)),'pages':pages,'obligations':obligations,'figure_inventory':{'required_artwork':0,'native_tables':2,'reason':'Sources contain text, equations, tables and code; logo is decorative. No instructional figure is omitted.'},'source_text_json_read':['extracted/mock1.pdf.json','extracted/mock1_solution.pdf.json'],'source_text_read':['extracted/mock1.pdf.txt','extracted/mock1_solution.pdf.txt']})
blocks=re.findall(r'\\begin\{Verbatim\}[^\n]*\n(.*?)\\end\{Verbatim\}',body,re.S)
dump('source-code.json',{'version':1,'source_byte_fidelity':False,'reason':'PDF-only sources, no original .py. Visible nesting is reconstructed with four-space indents; mathematical minus U+2212 is retained. No source code is executed.','blocks':[{'id':name,'order':i+1,'source':{'path':'source/exams/'+src,'physical_pages':[page],'lines':lines},'canonical_text':text.rstrip('\n'),'canonical_sha256':sha(text.rstrip('\n')),'whitespace_policy':'four-space reconstructed nesting; native selectable content including spaces and Unicode minus retained; numbers are presentation, not code','execution':'not executed'} for i,(name,src,page,lines,text) in enumerate(zip(['mock1-question-code','mock1-supplied-correction'],['mock1.pdf','mock1_solution.pdf'],[4,6],['1--18','1--8'],blocks))]})
gaps=[
('conditional-versions','qualification','source/exams/mock1_solution.pdf',2,'The source writes all conditioning values; conditional distributions are only canonical almost surely. Original retained and qualification visible.'),
('dimensionality-heuristic','qualification','source/exams/mock1_solution.pdf',2,'Six observations covering well and guaranteed far better estimation are heuristic, not universal guarantees. Original retained and qualified.'),
('active-does-not-imply-positive','qualification','source/exams/mock1_solution.pdf',5,'Active disk does not generally imply positive multiplier; independent exhaustive cases include zero multipliers.'),
('fresh-datasets-intention','source inconsistency','source/exams/mock1_solution.pdf',6,'Answers 4--5 describe intended corrected averaging, not actual buggy behaviour; answer 6 supplies correction, and visible notes reconcile.'),
('unicode-minus-code','source typography','source/exams/mock1.pdf',4,'PDF uses U+2212 code operators. Preserved in native reconstruction; runnable transcription requires ASCII minus. No original .py means source-byte fidelity unavailable.'),
('official-ellipsis','qualification','source/exams/mock1_solution.pdf',6,'Corrected listing is an eight-line excerpt ending in ellipsis, not full runnable function. Retained without invented official lines.'),
('simulation-order','ambiguity','source/exams/mock1_solution.pdf',6,'0.49 vs 0.51 has no explicit variable order; not asserted as verified function return order/output.'),
('final-integration','pending parent verification','',None,'Parent owns final clean/full PDFs, page maps and all-page visual review. Local wrapper tests do not certify final integration.'),
('date','missing metadata','source/exams/mock1.pdf',1,'No teaching date is given; academic year retained, no date invented.'),
]
dump('review-gaps.json',{'version':1,'missing_official_answers':0,'missing_teaching_content':0,'items':[{'id':i,'kind':kind,'source':{'path':path,'physical_page':page},'detail':detail,'disposition':'visible in both editions' if kind not in ['pending parent verification','missing metadata'] else kind} for i,kind,path,page,detail in gaps]})
print(json.dumps({'pages':len(pages),'pairs':len(pairs),'subparts':len(obligations),'points':sum(map(sum,marks)),'code_blocks':len(blocks)},indent=2))
