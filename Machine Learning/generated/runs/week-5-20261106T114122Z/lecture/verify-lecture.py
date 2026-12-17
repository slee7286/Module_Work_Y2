"""Independent, executable verification of Week 5 lecture mathematics/evidence.
No downloaded teaching code, external model endpoint, numpy or scipy required.
Run with the project's .venv/bin/python. Writes only lecture/verification-results.json.
"""
from pathlib import Path
import hashlib,importlib.util,json,math,re,sys
from fractions import Fraction as F
import pymupdf
O=Path(__file__).resolve().parent;R=O.parent
S='source/lectures/2026-11-02_05/'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[]
def check(name,ok,detail):
 checks.append({'name':name,'status':'pass' if ok else 'FAIL','actual':detail})
 if not ok:raise AssertionError((name,detail))
def close(a,b,tol=1e-10):return abs(a-b)<=tol

def dot(x,y):return sum(a*b for a,b in zip(x,y))
def matvec(A,x):return [dot(row,x) for row in A]
def solve(A,b):
 # Independently implemented pivoted Gauss--Jordan, used only on tiny test cases.
 a=[list(row)+[b[i]] for i,row in enumerate(A)];n=len(b)
 for j in range(n):
  p=max(range(j,n),key=lambda i:abs(a[i][j]));a[j],a[p]=a[p],a[j]
  assert a[j][j]!=0
  v=a[j][j];a[j]=[x/v for x in a[j]]
  for i in range(n):
   if i!=j:
    v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
 return [row[-1] for row in a]
def soft(z,l):return (1 if z>0 else -1 if z<0 else 0)*max(abs(z)-l,0)
def objective(X,y,b,l):
 n=len(y);return sum((yi-dot(xi,b))**2 for xi,yi in zip(X,y))/(2*n)+l*sum(abs(t) for t in b)
def ccd(X,y,l,tol=1e-13,maxiter=10000):
 n=len(y);p=len(X[0]);b=[0.]*p;r=list(y);history=[objective(X,y,b,l)];inv=0.
 for it in range(maxiter):
  old=b.copy()
  for j in range(p):
   x=[row[j] for row in X];r=[v+t*b[j] for v,t in zip(r,x)]
   a=dot(x,x)/n;z=dot(x,r)/n;b[j]=soft(z,l)/a
   r=[v-t*b[j] for v,t in zip(r,x)]
   inv=max(inv,max(abs(v-(yi-dot(xi,b))) for v,yi,xi in zip(r,y,X)))
   history.append(objective(X,y,b,l))
  if max(abs(v-w) for v,w in zip(old,b))<tol:break
 corr=[sum(row[j]*ri for row,ri in zip(X,r))/n for j in range(p)]
 kkt=max(abs(c-l*math.copysign(1,v)) if abs(v)>1e-9 else max(0,abs(c)-l) for c,v in zip(corr,b))
 return b,r,history,kkt,inv,it+1

def main():
 cov=json.loads((O/'coverage.json').read_text());body=(O/'body.tex').read_text()
 labels=re.findall(r'\\label\{([^}]+)\}',body)
 check('unique native labels',len(labels)==len(set(labels)),len(labels))
 check('body fragment has no preamble',all(x not in body for x in [r'\documentclass',r'\begin{document}',r'\usepackage']),len(body.encode()))
 # Check real frozen inputs, independent page totals and exact coverage sets.
 for name in ['lecture5.pdf','lecture5_sol.pdf']:
  d=pymupdf.open(R/'snapshot'/S/name);rows=[x for x in cov['pdf_pages'] if x['source']==S+name]
  check(name+' physical coverage',len(d)==90 and sorted(x['physical_page'] for x in rows)==list(range(1,91)),{'actual_pages':len(d),'ledger_entries':len(rows)})
 for name,expected in [('lecture_transcript_1.txt',1959),('lecture_transcript_2.txt',1711)]:
  lines=(R/'snapshot'/S/name).read_text().splitlines();rows=[x for x in cov['transcript_ranges'] if x['source']==S+name];seen=[i for x in rows for i in range(x['start_line'],x['end_line']+1)]
  check(name+' exact nonoverlapping coverage',len(lines)==expected and seen==list(range(1,expected+1)),{'actual_lines':len(lines),'covered':len(seen),'ranges':len(rows)})
 for name,h in cov['source_hashes'].items():check('source hash '+name,sha(R/'snapshot'/name)==h,h)
 check('coverage body hash current',sha(O/'body.tex')==cov['body_sha256'],sha(O/'body.tex'))
 check('all coverage targets exist',all(x['target_label'] in labels for x in cov['pdf_pages']+cov['transcript_ranges']),True)
 d1=pymupdf.open(R/'snapshot'/S/'lecture5.pdf');d2=pymupdf.open(R/'snapshot'/S/'lecture5_sol.pdf')
 textdiff=[i+1 for i in range(90) if d1[i].get_text()!=d2[i].get_text()]
 pixdiff=[i+1 for i in range(90) if d1[i].get_pixmap().samples!=d2[i].get_pixmap().samples]
 check('PDF edition text and visual differences exactly supplied answer pages',textdiff==pixdiff==[10,24,34,43,63],{'text_differences':textdiff,'raster_differences':pixdiff})
 check('all five main practice pairs protected as layout units',len(re.findall(r'\\begin\{minipage\}\{\\linewidth\}\s*\\subsubsection\{Practice:',body))==5,5)
 cites=re.findall(r'\\sourcecite\{\\detokenize\{([^{}]+)\}\}\{([^{}]+)\}',body)
 check('all citations selected sources',len(cites)>60 and all(x in cov['source_hashes'] for x,y in cites),len(cites))
 # Brace balance excluding TeX escaped braces; begin/end stacks.
 depth=0
 for i,ch in enumerate(body):
  if ch in '{}':
   escapes=0;k=i-1
   while k>=0 and body[k]=='\\':escapes+=1;k-=1
   if escapes%2:continue
   depth+=1 if ch=='{' else -1
   assert depth>=0
 check('brace balance',depth==0,depth)
 stack=[]
 for kind,env in re.findall(r'\\(begin|end)\{([^}]+)\}',body):
  if kind=='begin':stack.append(env)
  else:assert stack.pop()==env
 check('environment balance',not stack,stack)
 assets=json.loads((O/'figure-ledger.json').read_text());figmap=[]
 for f in assets:
  p=R/f['asset'];rect=f['crop_pdf_points'];area=(rect[2]-rect[0])*(rect[3]-rect[1]);fraction=area/(453.54*255.12)
  check(f['id']+' genuine crop exists',p.is_file() and '{'+f['asset']+'}' in body and fraction<.60,{'area_fraction_of_page':fraction,'sha256':sha(p)})
  pos=body.index('{'+f['asset']+'}');preceding=list(re.finditer(r'\\label\{([^}]+)\}',body[:pos]));figmap.append(dict(f,sha256=sha(p),body_label=preceding[-1][1]))
 check('main question count',len([q for q in cov['question_mappings'] if q.get('question_sources')])==5,5)
 for q in cov['question_mappings']:
  check(q['id']+' mapped in body',q['id'] in labels,q.get('supplied_written_answer'))
 # SGD independent rational computations.
 b=F(1);iters=[]
 for y in [3,-1,5]:b=b+2*F(1,4)*(y-b);iters.append(b)
 check('SGD first epoch exact',iters==[F(2),F(1,2),F(11,4)],list(map(str,iters)))
 check('OLS intercept mean',sum(map(F,[3,-1,5]))/3==F(7,3),'7/3')
 check('two-item batch normalisation',(-2*(3-1)-2*(-1-1))/2==0,0)
 # Native early-stop pseudocode, independently traced.
 j=0;v=math.inf;best=0;trace=[]
 for i,error in enumerate([5,4,4.2,3.8,3.9,4.0],1):
  if error<v:j=0;best=i*5;v=error
  else:j+=1
  trace.append(j)
  if j==2:break
 check('early-stop best vs last checkpoint',trace==[0,0,1,0,1,2] and best==20 and i*5==30,{'counter':trace,'best_step':best,'last_step':i*5})
 # Norms and quasi-norm counterexamples.
 x=[1,-2,3,1,1];y=[1,2,4,1,3];s=[a+b for a,b in zip(x,y)];v=sum(math.sqrt(abs(a)) for a in s);q=v*v
 check('all supplied norm values',math.sqrt(dot(x,x))==4 and sum(abs(a) for a in y)==11 and max(abs(a-b) for a,b in zip(x,y))==4,{'l2_x':4,'l1_y':11,'linf_difference':4,'quasinorm':q,'unrounded_root_sum':v})
 check('quasinorm printed numerical precision',close(q,55.8633432903,1e-9) and close(7.47**2,55.8009),q)
 check('quasinorm triangle/ball failure',2**(1/.5)>2 and 2**(1/.5-1)>1,{'f(e1+e2)':4,'midpoint_f':2})
 # Matrix inverse exercise with exact arithmetic.
 A=[[F(11,10),F(2)],[F(2),F(41,10)]];det=A[0][0]*A[1][1]-A[1][0]*A[0][1]
 inv=[[A[1][1]/det,-A[0][1]/det],[-A[1][0]/det,A[0][0]/det]]
 prod=[[sum(A[i][k]*inv[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
 check('ridge inverse exact',det==F(51,100) and prod==[[1,0],[0,1]],{'determinant':str(det),'inverse':[[float(a) for a in row] for row in inv]})
 check('OLS singular null vector',1*4-2*2==0 and dot([1,2],[2,-1])==0,{'determinant':0,'null_vector':[2,-1]})
 ridge=matvec(inv,[F(1),F(2)])
 check('ridge arbitrary-response coefficient formula',ridge==[F(10,51),F(20,51)],list(map(str,ridge)))
 # Ridge gradient/augmented-loss identity with independently selected finite data.
 X=[[1.,2.],[2.,-1.],[-1.,3.]];yy=[2.,-3.,1.];b=[.4,-.3];n=3;l=.7
 loss=lambda bb:sum((yi-dot(row,bb))**2 for row,yi in zip(X,yy))/n+l*dot(bb,bb)
 analytic=[2*sum(row[j]*(dot(row,b)-yi) for row,yi in zip(X,yy))/n+2*l*b[j] for j in range(2)]
 eps=1e-6;fd=[]
 for j in range(2):
  bp=b.copy();bm=b.copy();bp[j]+=eps;bm[j]-=eps;fd.append((loss(bp)-loss(bm))/(2*eps))
 check('ridge gradient finite differences',max(abs(a-c) for a,c in zip(analytic,fd))<1e-8,{'analytic':analytic,'finite_difference':fd})
 W=[[v/math.sqrt(n) for v in row] for row in X]+[[math.sqrt(l),0],[0,math.sqrt(l)]];vv=[v/math.sqrt(n) for v in yy]+[0,0]
 aug=sum((yi-dot(row,b))**2 for row,yi in zip(W,vv))
 check('ridge augmented OLS objective identity',close(aug,loss(b)),{'augmented_RSS':aug,'penalised_average_RSS':loss(b)})
 # Soft threshold checks for all branches and conventions, not just the exercise.
 vals=[soft(-.7,v) for v in [0,.2,.5,.7,1]]
 check('five supplied LASSO answers',all(close(a,b) for a,b in zip(vals,[-.7,-.5,-.2,0,0])),vals)
 worst=0
 for a in [.25,1.,4.]:
  for z in [-2.,-.7,-.2,0.,.2,.7,2.]:
   for l in [0.,.2,.7,1.]:
    bb=soft(z,l)/a;g=a*bb-z
    resid=abs(g+l*math.copysign(1,bb)) if bb else max(0,abs(z)-l)
    worst=max(worst,resid)
 check('soft threshold nonunit scale KKT grid',worst<1e-12,{'cases':3*7*4,'max_KKT_residual':worst})
 check('average vs half-average penalty conversion',all(close(soft(-.7,l/2),v) for l,v in zip([0,.2,.5,.7,1],[-.7,-.6,-.45,-.35,-.2])),True)
 # Subgradient supporting-line inequality, across kink and off-kink cases.
 gap=math.inf
 for at,gs in [(0,[-1,-.5,0,.5,1]),(1,[1]),(-1,[-1])]:
  for g in gs:
   for z in [-5,-1,-.01,0,.01,1,5]:gap=min(gap,abs(z)-abs(at)-g*(z-at))
 check('absolute-value supporting lines',gap>=-1e-12,{'minimum_support_gap':gap})
 # Non-orthogonal CCD checks: invariant, descent, KKT, zero threshold.
 raw=[[-3.,0.,1.],[-2.,1.,-1.],[-1.,-1.,2.],[1.,1.,0.],[2.,-1.,-2.],[3.,0.,0.]]
 means=[sum(row[j] for row in raw)/6 for j in range(3)];scales=[math.sqrt(sum((row[j]-means[j])**2 for row in raw)/6) for j in range(3)]
 Z=[[(v-means[j])/scales[j] for j,v in enumerate(row)] for row in raw]
 target=[2*z[0]-.7*z[1]+.3*z[2] for z in Z];l=.25
 bb,res,h,kkt,inv_error,its=ccd(Z,target,l)
 check('nonorthogonal CCD residual invariant/descent/KKT',inv_error<1e-10 and kkt<1e-9 and max(b-a for a,b in zip(h,h[1:]))<1e-10,{'coefficients':bb,'sweeps':its,'max_KKT':kkt,'residual_invariant_error':inv_error,'initial_objective':h[0],'final_objective':h[-1],'largest_objective_increase':max(b-a for a,b in zip(h,h[1:]))})
 lmax=max(abs(sum(row[j]*yi for row,yi in zip(Z,target))/6) for j in range(3))
 bzero,*_=ccd(Z,target,lmax);bsmall,*_=ccd(Z,target,.99*lmax)
 check('lambda-max KKT threshold and path nonzero',max(map(abs,bzero))<1e-12 and max(map(abs,bsmall))>0,{'lambda_max':lmax,'at_threshold':bzero,'below_threshold':bsmall})
 # Check original-unit reconstruction predictions, not only dimensional algebra.
 original_coeff=[v/s for v,s in zip(bb,scales)];intercept=-dot(means,original_coeff)
 err=max(abs(dot(z,bb)-(intercept+dot(row,original_coeff))) for row,z in zip(raw,Z))
 check('standardisation inverse and intercept',err<1e-12,{'max_prediction_error':err,'scales':scales,'original_coefficients':original_coeff,'intercept':intercept})
 # Deliberately collinear design: many coefficients, same fit/objective.
 duplicate=[[1.,1.],[-1.,-1.],[1.,1.],[-1.,-1.]];yd=[1.,-1.,1.,-1.];l=.25
 objectives=[objective(duplicate,yd,[t,.75-t],l) for t in [0,.1,.4,.75]]
 check('LASSO coefficient nonuniqueness counterexample',max(objectives)-min(objectives)<1e-12,{'distinct_coefficients':[[t,.75-t] for t in [0,.1,.4,.75]],'objectives':objectives,'common_fitted_coefficient_sum':.75})
 # Spectral early stopping exact identity versus non-equivalence to scalar ridge.
 d=[F(1),F(4)];alpha=F(1,10);k=2;filters=[1-(1-alpha*di)**k for di in d];lm=[di*(1-fi)/fi for di,fi in zip(d,filters)]
 check('early-stop vs ridge spectral counterexample',filters==[F(19,100),F(16,25)] and lm==[F(81,19),F(9,4)] and lm[0]!=lm[1],{'early_stop_filters':list(map(str,filters)),'required_distinct_lambdas':list(map(str,lm)),'heuristic_lambda':5,'heuristic_ridge_filters':['1/6','4/9']})
 bo=[F(2),F(-3)];bg=[F(0),F(0)]
 for _ in range(k):bg=[bi-alpha*di*(bi-oi) for bi,di,oi in zip(bg,d,bo)]
 check('GD recurrence equals derived spectral filter',bg==[fi*oi for fi,oi in zip(filters,bo)],list(map(str,bg)))
 check('Rayleigh positive-minimum restriction counterexample',F(1,100)**2<F(1,100) and min(F(1),F(4))==1,{'G':'diag(1,4)','unit_minimum':1,'v':[.01,0],'unnormalised_quadratic':.0001,'inf_over_nonzero':0})
 check('machine epsilon not smallest positive',sys.float_info.min<sys.float_info.epsilon and 1e-100>0,{'epsilon':sys.float_info.epsilon,'minimum_positive_normal':sys.float_info.min,'representable_1e-100':1e-100})
 # Gaussian MAP numerical identity under both normalisations.
 sigma2=F(2);tau2=F(3);Xf=[[F(1),F(2)],[F(2),F(-1)],[F(-1),F(3)]];yf=list(map(F,[2,-3,1]));n=3
 gram=[[sum(row[i]*row[j] for row in Xf) for j in range(2)] for i in range(2)];xy=[sum(row[j]*y for row,y in zip(Xf,yf)) for j in range(2)]
 ridge_matrix=[[gram[i][j]+(sigma2/tau2 if i==j else 0) for j in range(2)] for i in range(2)]
 map_r=solve(ridge_matrix,xy);prec=[[gram[i][j]/sigma2+(1/tau2 if i==j else 0) for j in range(2)] for i in range(2)];map_p=solve(prec,[v/sigma2 for v in xy])
 check('Gaussian posterior MAP/ridge scaling exact',map_r==map_p,{'MAP':list(map(str,map_r)),'RSS_lambda':str(sigma2/tau2),'average_RSS_lambda':str(sigma2/(n*tau2))})
 # Laplace negative log-posterior objective rescaling check.
 sig=2.;tau=3.;rss=7.;pnorm=1.8;n=5
 nlp=rss/(2*sig)+pnorm/tau
 avg=rss/n+2*sig/(n*tau)*pnorm
 half=rss/(2*n)+sig/(n*tau)*pnorm
 check('Laplace MAP penalty scaling',close(nlp*2*sig/n,avg) and close(nlp*sig/n,half),{'negative_log_posterior':nlp,'average_RSS_scaled':avg,'half_average_scaled':half})
 # Best subset monotonicity and nonconvexity on small independently defined data.
 # Orthogonal identity design y=(3,1,.2): best RSS by retaining largest k values.
 best=[sum(v*v for v in [3,1,.2][k:]) for k in range(4)]
 check('at-most subset nested RSS monotonicity',all(b<=a for a,b in zip(best,best[1:])),best)
 check('cardinality nonconvex midpoint',sum(v!=0 for v in [.5,.5])>1 and sum(v!=0 for v in [1,0])==1,{'feasible_endpoints':[[1,0],[0,1]],'infeasible_midpoint':[.5,.5]})
 path=[lmax*math.exp(i/9*math.log(1e-4)) for i in range(10)]
 ratios=[b/a for a,b in zip(path,path[1:])]
 check('log-spaced lambda path endpoints/ratio',close(path[0],lmax) and close(path[-1],1e-4*lmax) and max(ratios)-min(ratios)<1e-12,{'path':path,'common_ratio':ratios[0]})
 # Source artwork hashes + actual independent output references.
 pdf=O/'lecture-preview.pdf';preview={}
 if pdf.exists():
  doc=pymupdf.open(pdf);text='\n'.join(p.get_text() for p in doc);preview={'path':pdf.name,'pages':len(doc),'sha256':sha(pdf),'selectable_text_characters':len(text)}
  for token in ['Regularisation','Subgradients','Coordinate','Mallows','non-examinable']:
   # case insensitive tokens; coordinate appears lower-case in some fonts/extraction.
   check('preview selectable '+token,token.lower() in text.lower(),token)
 else:preview={'status':'not built; parent integration required'}
 result={'status':'pass','checks_passed':len(checks),'checks_failed':0,'checks':checks,'counts':cov['counts'],'source_hashes':cov['source_hashes'],'body_sha256':sha(O/'body.tex'),'verifier_sha256':sha(__file__),'figure_mappings':figmap,'question_mappings':cov['question_mappings'],'page_mapping_file':'coverage.json','transcript_range_mapping_file':'coverage.json','preview':preview,'environment':{'python':sys.version,'executable':sys.executable,'packages':{m:bool(importlib.util.find_spec(m)) for m in ['pymupdf','PIL','numpy','scipy','sympy']}},'limits':['Numerical/exact small-case checks do not prove general theorems.','No downloaded teaching code executed.','Final six PDFs/integrated physical-page review are parent-owned; preview only.']}
 (O/'verification-results.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'status':result['status'],'checks_passed':len(checks),'counts':cov['counts'],'preview':preview},indent=2))
if __name__=='__main__':
 try:
  main()
 except Exception as exc:
  failure={'status':'FAIL','checks_passed':sum(c['status']=='pass' for c in checks),'checks_failed':sum(c['status']=='FAIL' for c in checks),'checks':checks,'exception':repr(exc),'source_hashes':{S+n:sha(R/'snapshot'/S/n) for n in ['lecture5.pdf','lecture5_sol.pdf','lecture_transcript_1.txt','lecture_transcript_2.txt']},'body_sha256':sha(O/'body.tex'),'verifier_sha256':sha(__file__)}
  (O/'verification-results.json').write_text(json.dumps(failure,indent=2)+'\n')
  raise
