#!/usr/bin/env python3
"""Independent checks; supplied Python is read only as bytes, NEVER executed.
Numerics use only the standard library. Optional fitz makes labelled new plots.
All writes are confined to this tutorial directory.
"""
from pathlib import Path
from fractions import Fraction as F
from statistics import NormalDist, mean, stdev, pstdev
import random, math, json, re, hashlib, csv
O=Path(__file__).resolve().parent
B=O.parent
SOURCES=B/'snapshot/source/tutorials/2026-10-22_03'
body_bytes=(O/'body.tex').read_bytes()
body=body_bytes.decode().replace('\r\n','\n')
checks=[]
def check(name,test,details=None):
    checks.append({'name':name,'passed':bool(test),'details':details})
    if not test: raise AssertionError(name)
def normtext(t):return re.sub(r'\s+','',t)
def untex(t):
    for k,v in [(r'\textbackslash{}','\\'),(r'\textasciicircum{}','^'),(r'\textasciitilde{}','~')]:t=t.replace(k,v)
    return re.sub(r'\\([{}_&#%$])',r'\1',t)
# Exact bytes and complete source line sequence, not a reimplementation of source.
provided=(SOURCES/'ps2_p4_sol.py').read_bytes()
m=re.search(rb'% BEGIN EXACT PROVIDED PYTHON\n\\begin\{Verbatim\}\[[^\n]*\]\n(.*?)\\end\{Verbatim\}\n% END EXACT PROVIDED PYTHON',body_bytes,re.S)
check('provided_python_exact_bytes',m is not None and m.group(1)==provided,{'source_sha256':hashlib.sha256(provided).hexdigest(),'lines':len(provided.splitlines())})
check('provided_python_44_lines',len(provided.splitlines())==44)
check('wrapping_verbatim',all('breaklines=true' in x and 'breakanywhere=true' in x for x in re.findall(r'\\begin\{Verbatim\}\[([^\n]*)\]',body)))
# Sources/page accounting and sequential question-answer pairing.
pairs=json.loads((O/'practice-pairing.json').read_text())['pairs']
check('eighteen_question_answer_pairs',len(pairs)==18)
markers=re.findall(r'% BEGIN (QUESTION|ANSWER) ([-\w]+)',body)
expected=[(kind,p['question_id']) for p in pairs for kind in ['QUESTION','ANSWER']]
check('questions_immediately_paired_in_order',markers==expected)
check('no_invented_page12_question',('q:poll-12' not in body) and '\\label{poll-context:12}' in body)
for p in pairs:
    block=re.search(r'% BEGIN QUESTION '+p['question_id']+r'\n(.*?)% END QUESTION '+p['question_id'],body,re.S).group(1)
    answer=re.search(r'% BEGIN ANSWER '+p['question_id']+r'\n(.*?)% END ANSWER '+p['question_id'],body,re.S).group(1)
    check('answer_authority_'+p['question_id'],p['answer_authority'] in answer)
    if p['question_id'].startswith('poll'):
        check('option_count_'+p['question_id'],block.count('\\item ')==p['option_count'])
        ev=next(x for x in json.loads((O/'poll-evidence.json').read_text()) if x['page']==p['question_pages'][0])
        if ev['page']!=3:
            check('question_source_text_'+p['question_id'],normtext(ev['question']) in normtext(untex(block)))
            check('all_option_source_text_'+p['question_id'],all(normtext(v) in normtext(untex(block)) for v in ev['options']))
        else:
            check('four_formula_options_from_visual_evidence',all(v in block for v in ev['options']))
    for k in ['question_source','answer_source','additional_answer_source']:
        s=p.get(k)
        if s and s.startswith('source/'):
            check('source_exists_'+p['question_id']+'_'+k,(B/'snapshot'/s).is_file())
for source in re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}',body):
    check('citation_target_'+source,(B/'snapshot'/source).is_file())
assets=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)
for a in assets:check('asset_target_'+a,(B/a).is_file())
check('fragment_begins_subsection',body.startswith('\\subsection'))
check('no_document_wrapper','\\begin{document}' not in body and '\\documentclass' not in body)
# Source-backed prose anchors and native mathematical/table obligations for PS2.
anchors={1:['Which label should you predict','What would happen to your prediction','Discuss whether','Could you come up with a different loss function','Can you find a classifier','Prove its optimality'],2:['Compute the marginal distributions','Find the conditional distribution','Compute the conditional expectation','Find the overall expectation'],3:['Write code to draw a set','Execute the code again','Show that the random variable','Are the histograms exactly the same','two histograms of standard normals'],4:['pointwise standard errors','Interpret the results','Does this show that the weird estimator','keep them fixed for your simulation']}
for i,phrases in anchors.items():
    src=json.loads((B/'extracted/PS2.pdf.json').read_text())[i-1]['text']
    src=re.sub(r'-\s*\n','',src)
    q=re.search(r'% BEGIN QUESTION ps2-'+str(i)+r'\n(.*?)% END QUESTION ps2-'+str(i),body,re.S).group(1)
    for phrase in phrases:
        check('PS2_source_and_native_anchor_'+str(i)+'_'+phrase,compact_phrase:=normtext(phrase).lower() in normtext(src).lower() and normtext(phrase).lower() in normtext(q).lower())
    check('PS2_native_subpart_count_'+str(i),q.count('\\item ')=={1:6,2:4,3:6,4:5}[i])
required={1:[r'\mathbb P[Y=1\mid X=x]=0.7',r'\mathbb P[Y=0\mid X=x]=0.3',r'\mathbb P[Y=1\mid X=x]=0.5001',r'\mathbb P[Y=0\mid X=x]=0.4999'],2:[r'$Y=0$&0.1&0.1&0.2',r'$Y=1$&0.1&0.3&0.2'],3:[r'$F:\mathbb R\to[0,1]$',r'$F^{-1}(U)$',r'$n=50$'],4:[r'\boldsymbol\mu=(\mu_1,\mu_2,\ldots,\mu_d)\in\mathbb R^d',r'\frac1n\sum_{i=1}^n X_i',r'n\sum_{j=1}^d(\hat\mu_j^{\mathrm{mean}})^2',r'$d=2,n=5$',r'$d=5,n=5$',r'$S=10000$']}
for i,tokens in required.items():
    q=re.search(r'% BEGIN QUESTION ps2-'+str(i)+r'\n(.*?)% END QUESTION ps2-'+str(i),body,re.S).group(1)
    check('PS2_complete_native_math_table_'+str(i),all(t in q for t in tokens))
# Exact rational checks: decisions, conditional distributions and expectations.
joint=[[F(1,10),F(1,10),F(2,10)],[F(1,10),F(3,10),F(2,10)]]
px=[sum(joint[y][x] for y in range(2)) for x in range(3)]
py=[sum(r) for r in joint]
post=[joint[1][x]/px[x] for x in range(3)]
check('joint_mass_one',sum(px)==1)
check('marginals',px==[F(1,5),F(2,5),F(2,5)] and py==[F(2,5),F(3,5)])
check('conditionals',post==[F(1,2),F(3,4),F(1,2)])
check('iterated_expectations',sum(a*c for a,c in zip(px,post))==py[1]==F(3,5))
p=F(7,10);a=1;b=10
check('cost_sensitive_losses',p*a==F(7,10) and (1-p)*b==3 and p<F(b,a+b))
check('both_01_decisions_one',F(7,10)>F(1,2) and F(5001,10000)>F(1,2))
check('threshold_and_tie',(1-F(10,11))*10==F(10,11))
# Independent derivative check for conditional squared risk minimisation.
for posterior in [0.5,0.75]:
    def risk(t):return posterior*(1-t)**2+(1-posterior)*t*t
    h=1e-4
    derivative=(risk(posterior+h)-risk(posterior-h))/(2*h)
    curvature=(risk(posterior+h)-2*risk(posterior)+risk(posterior-h))/(h*h)
    check('squared_risk_derivative_'+str(posterior),abs(derivative)<1e-9 and abs(curvature-2)<1e-6,{'derivative':derivative,'second_derivative':curvature})
normal=NormalDist()
for u in [.001,.025,.2,.5,.8,.975,.999]:check('inverse_normal_'+str(u),abs(normal.cdf(normal.inv_cdf(u))-u)<1e-12)
r1=random.Random(21);r2=random.Random(21)
check('seed_reproducibility',[r1.random() for _ in range(50)]==[r2.random() for _ in range(50)])
# Shapes verified with intentionally authored list arrays, no source imports.
n,d,T=5,3,4
sample=[[10*i+j for j in range(d)] for i in range(n)]
column_means=[mean(row[j] for row in sample) for j in range(d)]
check('axis0_shape_and_values',column_means==[20,21,22] and len(column_means)==d)
est=[[[s+j for j in range(d)],[s-j for j in range(d)]] for s in range(T)]
check('estimates_shape',[len(est),len(est[0]),len(est[0][0])]==[T,2,d])
selected=[trial[0] for trial in est]
errs=[[v-2 for v in row] for row in selected]
losses=[sum(e*e for e in row) for row in errs]
wrong=[sum(v-2**2 for v in row) for row in selected]
check('slicing_broadcast_square_sum',[len(errs),len(errs[0])]==[T,d] and losses==[5,2,5,14])
check('literal_poll10_not_squared_loss',wrong!=losses and wrong==[-9,-6,-3,0],{'literal_expression':wrong,'actual_squared_losses':losses})
flat=[v for row in selected for v in row]
check('pooled_std_not_loss_std',not math.isclose(pstdev(flat),stdev(losses)),{'entry_std':pstdev(flat),'trial_loss_std':stdev(losses)})
mu_grid=[-3+6*i/99 for i in range(100)]
check('Mu_shape_endpoints',len(mu_grid)==100 and mu_grid[0]==-3 and mu_grid[-1]==3)
zero_list=[0.0]*len(mu_grid)
check('risk_container_python_list',isinstance(zero_list,list) and len(zero_list)==100 and all(isinstance(x,float) for x in zero_list))
check('poll3_shrinkage_factor',math.isclose(1-3/(5*(1**2+2**2)),.88))
check('band_width_scaling',math.isclose(3.92*2/math.sqrt(400),.5*(3.92*2/math.sqrt(100))))
# Small deterministic Monte Carlo experiment of our own. Sample means have the
# exact N_d(mu, I/n) law, so no original nested n-observation loop is needed.
RNG=random.Random(20261106);REPS=10000;N=5
results=[]
def experiment(vector,tag):
    dimension=len(vector);lv=[];lw=[]
    for _ in range(REPS):
        obs=[RNG.gauss(v,1/math.sqrt(N)) for v in vector]
        radius=sum(x*x for x in obs)
        shrink=max(0.0,1-(dimension-2)/(N*radius)) if radius else 0.0
        lv.append(sum((x-v)**2 for x,v in zip(obs,vector)))
        lw.append(sum((shrink*x-v)**2 for x,v in zip(obs,vector)))
    avg,js=mean(lv),mean(lw)
    return {'case':tag,'dimension':dimension,'true_mean':vector,'mean_risk':avg,'js_risk':js,'mean_mcse':stdev(lv)/math.sqrt(REPS),'js_mcse':stdev(lw)/math.sqrt(REPS),'paired_difference':mean(x-y for x,y in zip(lv,lw)),'paired_difference_mcse':stdev([x-y for x,y in zip(lv,lw)])/math.sqrt(REPS),'replications':REPS}
for dimension in [2,5]:
    for i in range(25):
        mu=-3+i/4
        r=experiment([mu]*dimension,'common');r['mu']=mu;results.append(r)
        check('mean_risk_analytic_'+str(dimension)+'_'+str(mu),abs(r['mean_risk']-dimension/N)<6*r['mean_mcse'])
        if dimension==2:check('d2_identical_'+str(mu),r['mean_risk']==r['js_risk'])
        if dimension==5 and mu==0:check('d5_zero_improvement',r['paired_difference']>6*r['paired_difference_mcse'])
unequal=[-2.4,-1.1,.3,1.5,2.8]
u=experiment(unequal,'fixed unequal');results.append(u)
check('unequal_mean_risk_analytic',abs(u['mean_risk']-1)<6*u['mean_mcse'])
check('unequal_mean_improvement',u['paired_difference']>3*u['paired_difference_mcse'],u)
(O/'independent-numerics.json').write_text(json.dumps({'seed':20261106,'algorithm':'independently authored stdlib Gaussian sample-mean simulation; never executes supplied code','n':N,'replications_per_setting':REPS,'settings':len(results),'results':results},indent=2)+'\n')
with (O/'independent-risk.csv').open('w') as f:
    writer=csv.writer(f);writer.writerow(['dimension','mu','mean_risk','js_risk','mean_mcse','js_mcse'])
    for r in results:
        writer.writerow([r['dimension'],r.get('mu','unequal'),r['mean_risk'],r['js_risk'],r['mean_mcse'],r['js_mcse']])
# Vector-art figures of the independent results, with correct loss-based MCSEs.
plots=[]
try:
    import pymupdf as fitz
    for dimension in [2,5]:
        rows=[r for r in results if r['case']=='common' and r['dimension']==dimension]
        doc=fitz.open();page=doc.new_page(width=560,height=300)
        xmax=3;ymax=1.15 if dimension==5 else .5
        def xy(x,y):return fitz.Point(55+(x+3)*475/6,250-y*205/ymax)
        page.insert_text((55,20),f'Independent practice: n=5, d={dimension}, S=10000',fontsize=11)
        page.insert_text((55,35),'Risk +/- 1.96 MCSE (SD of trial squared losses / sqrt(S))',fontsize=9)
        for axis in [[(-3,0),(3,0)],[(-3,0),(-3,ymax)]]:page.draw_polyline([xy(*v) for v in axis],color=(0,0,0),width=.7)
        for y in [0,.2,.4] if dimension==2 else [0,.25,.5,.75,1]:
            point=xy(-3,y);page.insert_text((20,point.y+3),str(y),fontsize=8);page.draw_line(point,xy(3,y),color=(.85,.85,.85),width=.3)
        for x in range(-3,4):page.insert_text((xy(x,0).x-4,265),str(x),fontsize=8)
        for risk,se,color in [('mean_risk','mean_mcse',(0,.45,.70)),('js_risk','js_mcse',(.90,.62,0))]:
            upper=[xy(r['mu'],r[risk]+1.96*r[se]) for r in rows]
            lower=[xy(r['mu'],r[risk]-1.96*r[se]) for r in rows]
            page.draw_polyline(upper+lower[::-1],closePath=True,color=None,fill=color,fill_opacity=.17)
            page.draw_polyline([xy(r['mu'],r[risk]) for r in rows],color=color,width=1.5,dashes='[4 2]' if risk=='js_risk' else None)
        page.insert_text((220,286),'True common mean mu',fontsize=9)
        page.insert_text((350,48),'Blue: mean; orange dashed: JS+',fontsize=8)
        target=O/f'figures/independent-risk-d{dimension}.pdf';doc.save(target,no_new_id=True);doc.close();plots.append(str(target.relative_to(B)))
except ImportError:
    pass
# A source-native obligation ledger, separate from numerical assertions.
page_ledger=[]
for name,count in [('PS2.pdf',4),('PS2_sol.pdf',7),('tutorials_w_c_19_10_2026.pdf',15)]:
    source_pages=json.loads((B/'extracted'/f'{name}.json').read_text())
    check('source_page_total_'+name,len(source_pages)==count)
    for p in range(1,count+1):
        if name=='PS2.pdf':target=f'q:ps2-{p}'
        elif name=='PS2_sol.pdf':target=f'a:ps2-{1 if p<3 else 2 if p==3 else 3 if p<6 else 4}'
        else:target='poll-context:12' if p==12 else f'q:poll-{p:02}'
        check('ledger_target_'+name+'_'+str(p),'\\label{'+target+'}' in body)
        page_ledger.append({'source':'source/tutorials/2026-10-22_03/'+name,'physical_page':p,'native_target':target,'role':'code-only' if name.startswith('tutorials_') and p==12 else 'question' if name=='PS2.pdf' or name.startswith('tutorials_') else 'official answer','visual_evidence':'source-renders/'+name[:-4]+f'/p{p:03}.png','visual_inspected':True,'native_reproduction':True})
obligations=[]
labels={1:['0-1 decision','near-tie decision','suitability of symmetric loss','alternative loss','outperform 0-1 Bayes for altered loss','bonus optimal rule and proof'],2:['marginals','all conditional distributions','conditional means and ML interpretation','iterated expectations comparison'],3:['50 uniforms and histogram code','repeat run and reproducibility','inverse-transform proof','50 normals and all three histogram comparisons'],4:['d2 n5 risk plot','d5 n5 risk plot','bonus pointwise errors with opacity','interpret estimator regions','extra bonus dominance versus finite simulation','extra bonus fixed unequal means simulation and interpretation']}
for i,names in labels.items():
    for j,name in enumerate(names,1):obligations.append({'id':f'ps2-{i}-obligation-{j}','description':name,'question_target':f'q:ps2-{i}','answer_target':f'a:ps2-{i}','status':'covered','supplementary_material':i==4 and j>=3})
coverage={'source_pdf_page_count':26,'source_pdf_pages':page_ledger,'ps2_problem_count':4,'ps2_obligation_count':len(obligations),'ps2_obligations':obligations,'poll_source_page_count':15,'question_bearing_poll_page_count':14,'code_only_poll_pages':[12],'poll_options':{'pages_with_four_options':[1,2,3,4,5,6,7,8,9,10,11,13,15],'page14':'three blank option slots; no text supplied','total_text_or_formula_options':52},'provided_code':{'source':'source/tutorials/2026-10-22_03/ps2_p4_sol.py','line_count':44,'line_targets':[{'line':i,'native_target':'a:ps2-4','sha256':hashlib.sha256(line).hexdigest()} for i,line in enumerate(provided.splitlines(keepends=True),1)],'executed':False},'asset_targets':assets,'independent_plots':plots,'omissions':[{'pages':'all poll pages','content':'Menti branding, decorative rules, repeated Results tables','reason':'decorative/duplicate; unique question/options/code retained natively and zero-score metadata retained'},{'pages':'poll 1–11','content':'eleven identical code-panel images','reason':'all code reproduced once natively before dependent questions; no raster code used'},{'pages':'poll 14–15','content':'duplicate plot artwork','reason':'pixel-identical crop from page 14 reused for page 15; page 13 retains its own source crop'}],'validation_scope':'Source renders inspected as contact sheets, with enlarged raster panels 1,3,12,14 and full PS2_sol code pages. Parent owns final six integrated PDFs.'}
(O/'coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2)+'\n')
check('twenty_six_pages_accounted',len(page_ledger)==26)
result={'body_sha256':hashlib.sha256(body_bytes).hexdigest(),'render_verification':json.loads((O/'render-verification.json').read_text()) if (O/'render-verification.json').exists() else None,'passed':all(c['passed'] for c in checks),'checks_count':len(checks),'checks':checks,'provided_code_executed':False,'independent_settings':len(results),'replications_per_setting':REPS,'independent_plot_paths':plots,'limits':['Numerical checks do not prove James–Stein uniform dominance.','No official poll answers exist in these inputs.','Final component/master integration and all-six-PDF review belong to parent.']}
(O/'verification-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'pdf_source_pages':len(page_ledger),'pairs':len(pairs),'provided_code_lines':44,'independent_settings':len(results),'plots':plots,'unequal_mean_check':u},indent=2))
