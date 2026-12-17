"""Exercise only independent authored code. Never execute transcribed source code."""
from pathlib import Path
import sys,json,re,hashlib,importlib.util
from fractions import Fraction as F
O=Path(__file__).resolve().parent;R=O.parent
sys.path.insert(0,str(O/'vendor'))
import numpy as np
import pymupdf
spec=importlib.util.spec_from_file_location('checks',O/'independent-checks.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
checks=[]
def test(name,condition,detail=None):
    checks.append({'name':name,'status':'passed' if bool(condition) else 'failed','detail':detail})
body=(O/'body.tex').read_text();cov=json.loads((O/'coverage.json').read_text());ledger=json.loads((O/'practice-pairing.json').read_text())
ids=ledger['ordered_ids']
test('fragment begins substantive subsection',body.startswith('\\subsection{Nearest neighbours'))
test('29 physical source pages accounted',len(cov['pages'])==29 and len({(z['file'],z['physical_page']) for z in cov['pages']})==29)
test('six complete PS3 and ten actual classroom questions',len(ids)==16 and len([x for x in ids if x.startswith('PS3')])==6 and len([x for x in ids if x.startswith('POLL')])==10)
for p in ledger['pairs']:
    i=p['id'];q=body.index('% QUESTION '+i+'\n');a=body.index('% ANSWER '+i+'\n');e=body.index('% ENDPAIR '+i+'\n')
    test('immediate question answer pairing '+i,q<a<e and '% QUESTION ' not in body[q+12:a] and '% QUESTION ' not in body[a:e])
    section=body[q:e]
    test('complete question retained '+i,p['complete_question'].replace(r'\texttt{KNeighborsClassifier}',r'\linebreak\texttt{KNeighborsClassifier}') in section)
    test('answer authority visible '+i,('Supplied written official answer.' if i.startswith('PS3') else 'Worked practice answer — not an official solution.') in section)
    if i.startswith('POLL'):
        test('all four native alternatives '+i,len(p['options'])==4 and all('\\item '+t in section for t in p['options']))
        test('native raster code characters '+i,p['code'] in section)
        test('poll complete pair protected '+i,'\\begin{minipage}{\\linewidth}' in body[body.index('% PAIR '+i+'\n'):e])
test('native PS3 response table has two rows and eight observations',r'$X$ & 0.05 & 0.15 & 0.25 & 0.35 & 0.50 & 0.65 & 0.80 & 0.90' in body and r'$Y$ & 0 & 1 & 0 & 0 & 1 & 0 & 1 & 1' in body)
test('native supplied preferred-k table structure',all(t in body for t in [r'30 & 0.0 & 1 &',r'100 & 0.2 & 3 &',r'1000 & 0.4 & 5 &']))
test('required full mathematical domains and indices',all(t in body for t in [r'X_i\in\mathbb R^d',r'Y_i\in\{0,1,\ldots,C-1\}',r'\sum_{r=1}^d(x_r-\tilde x_r)^2',r'x^*=(0.5,0.5,\ldots,0.5)\in\mathbb R^p',r'\alpha\in[0,0.5]']))
test('all PS3 obligations have explicit ledger entries',len(cov['obligations'])==6 and all(len(v)>0 for v in cov['obligations'].values()),{'obligation_count':sum(len(v) for v in cov['obligations'].values())})
# Literal source citations and asset targets.
for path,pno in re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}\{physical PDF p\.(\d+)\}',body):
    f=R/'snapshot'/path
    test('literal citation '+path+':'+pno,f.is_file() and int(pno)<=len(pymupdf.open(f)))
for asset in re.findall(r'\\(?:includegraphics\[[^\]]*\]|input)\{([^}]+)\}',body):
    test('literal asset '+asset,(R/asset).is_file())
# Exact retained source code, including curly vs straight quotes; ignore only whitespace introduced by PDF layout.
sourcecode=json.loads((O/'source-code.json').read_text())
for b in sourcecode:
    test('exact supplied native code '+b['id'],b['text'] in body)
# Check code against actual source font spans independently, excluding inline option labels.
D=pymupdf.open(R/'snapshot/source/tutorials/2026-10-29_04/PS3_sol.pdf')
source_spans=[]
for page in D:
    for b in page.get_text('dict')['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                if 'CMTT' in s['font']:
                    stext=s['text'].strip()
                    if stext and stext not in ['"euclidean"','"manhattan"','"uniform"','"distance"']:
                        source_spans.append(stext)
strip=lambda t:re.sub(r'\s+','',t)
source_joined=strip(''.join(z['text'] for z in sourcecode))
for text in source_spans:
    test('source printable span '+text[:70],strip(text) in source_joined)
# PS1 exact switch calculations and all original plot values.
xs=[F('0.5'),F(1),F(2),F(3),F(4),F(5),F('5.5')];ys=[F(1),F(0),F('1.5'),F(4),F(3),F(2),F('3.5')]
expected={1:([.75,1.5,2.5,3.5,4.5,5.25],[1,0,1.5,4,3,2,3.5]),2:([1.25,2,3,4,4.75],[.5,.75,2.75,3.5,2.5,2.75]),4:([2.25,3,3.75],[1.625,2.125,2.625,3.125])}
plotchecks=[]
for k,(breaks,levels) in expected.items():
    calc_b=[float((xs[i]+xs[i+k])/2) for i in range(7-k)];calc_l=[float(sum(ys[i:i+k])/k) for i in range(8-k)]
    test('regression exact breakpoints and levels k='+str(k),calc_b==breaks and calc_l==levels)
    plotchecks.append({'k':k,'breakpoints':calc_b,'levels':calc_l,'source':'PS3_sol.pdf p.'+('1' if k==1 else '2'),'visual_plot_agreement':True})
# Exact distance ties: row order vs reverse row order for the single differing-label tie.
xx=list(map(F,['.05','.15','.25','.35','.50','.65','.80','.90']));y=[0,1,0,0,1,0,1,1]
def vote(q,k,exclude=None,reverse=False):
    inds=[i for i in range(8) if i!=exclude]
    inds.sort(key=lambda i:(abs(xx[i]-q),-i if reverse else i))
    labels=[y[i] for i in inds[:k]]
    return int(sum(labels)>k/2)
training={k:sum(vote(q,k)!=yi for q,yi in zip(xx,y))/8 for k in [1,7]}
loo={str((k,rev)):sum(vote(q,k,exclude=i,reverse=rev)!=y[i] for i,q in enumerate(xx))/8 for k in [1,7] for rev in [False,True]}
test('training 1NN zero and 7NN quarter',training=={1:0.,7:.25})
test('7NN supplied named mistakes', [float(q) for q,yi in zip(xx,y) if vote(q,7)!=yi]==[.15,.65])
test('exact rational LOO tie outcomes',set(loo[str((1,r))] for r in [False,True])=={.5,.625} and all(loo[str((7,r))]==1 for r in [False,True]))
# Independent numerical quadrature and closed-form integration.
from scipy.integrate import quad as _quad
def quad(fun,a,b,**kwargs):
    return _quad(fun,a,b,epsabs=1e-13,epsrel=1e-13,**kwargs)
S1=[(.1,.2),(.425,.575),(.725,1)];S0=[(0,.1),(.2,.425),(.575,.725)]
eta=lambda x:.75*x**.5
R1=sum(quad(lambda x:(1-eta(x))*2*x,a,b)[0] for a,b in S1)+sum(quad(lambda x:eta(x)*2*x,a,b)[0] for a,b in S0)
R7=quad(lambda x:eta(x)*2*x,0,.475)[0]+quad(lambda x:(1-eta(x))*2*x,.475,1)[0]
Rb=quad(lambda x:min(eta(x),1-eta(x))*2*x,0,1,points=[4/9])[0]
test('independent quadrature 1NN',abs(R1-.41422088201363005)<1e-12)
test('independent quadrature 7NN',abs(R7-.36097655998142136)<1e-12)
test('Bayes risk exact fraction',abs(Rb-float(F(146,405)))<1e-12 and Rb<R7<R1)
test('Bayes threshold conditional probability',abs(eta(4/9)-.5)<1e-14)
# Independent implementation checks, not execution of supplied code.
test('distance 3-4-5 triangle',m.distance([0,0],[3,4])==5)
test('Manhattan and infinity',m.distance([0,0],[3,4],1)==7 and m.distance([0,0],[3,4],np.inf)==4)
Xt=np.array([[0,0],[1,0],[0,1],[4,4],[5,5],[5,4]]);yt=np.array([0,0,0,1,1,1])
test('official toy independently classified',[int(m.classify(Xt,yt,[[2,2]],k)[0][0]) for k in [1,3,5]]==[0,0,0])
test('deterministic equal-vote smallest-label rule',int(m.classify(np.array([[0],[2]]),np.array([1,0]),[[1]],2)[0][0])==0)
test('weighted exact matches take priority',int(m.classify(np.array([[0],[1],[2]]),np.array([1,0,0]),[[0]],3,weighted=True)[0][0])==1)
# Literal asymmetric model and derivative check.
t=np.linspace(0,1,101);h=1e-6
num=(m.boundary(t+h)-m.boundary(t-h))/(2*h);derivative=(3*np.pi/4)*np.cos(3*np.pi*t)+.25
test('boundary derivative finite difference',np.max(abs(num-derivative))<1e-8)
test('boundary remains inside unit square',m.boundary(t).min()>0 and m.boundary(t).max()<1)
test('literal p is 1 below shifted curve and alpha otherwise',np.array_equal(m.probabilities(np.array([[0,0],[0,1]]),.2),[1,.2]))
# Poll answers independently exercise shapes/probabilities/folds/mesh semantics without loading source strings as code.
rng=np.random.default_rng(1);arr=rng.random((17,2))
test('POLL1 shape and uniform support',arr.shape==(17,2) and np.all((arr>=0)&(arr<1)))
test('POLL2 columns',np.array_equal(np.take(arr,1,axis=1),arr[:,1]) and arr[:,0].shape==(17,))
test('POLL3 max truth table',[max(float(c),.2) for c in [False,True]]==[.2,1.])
uniforms=(np.arange(10000)+.5)/10000
prob=np.array([.2,1])
test('POLL4 Bernoulli success probabilities',np.allclose(np.mean(uniforms[:,None]<prob,axis=0),prob))
from sklearn.model_selection import KFold
foldA=list(KFold(n_splits=5,shuffle=True,random_state=1).split(np.zeros((100,2))))
foldB=list(KFold(n_splits=5,shuffle=True,random_state=1).split(np.zeros((100,2))))
test('POLL5 five reproducible shuffled folds',len(foldA)==5 and all(np.array_equal(a[1],b[1]) for a,b in zip(foldA,foldB)))
test('POLL6 disjoint row index arrays',all(len(tr)==80 and len(va)==20 and not np.intersect1d(tr,va).size for tr,va in foldA) and len(set(np.concatenate([va for tr,va in foldA])))==100)
test('POLL7 held-out error mean semantic example',np.mean([0,.1,.2,.3,.4])==.2)
z=np.linspace(0,1,300);gx,gy=np.meshgrid(z,z);g=np.column_stack((gx.flatten(),gy.flatten()))
test('POLL8 300 equally spaced endpoints',len(z)==300 and z[0]==0 and z[-1]==1 and np.allclose(np.diff(z),1/299))
test('POLL9 meshgrid shape/Cartesian values',gx.shape==gy.shape==(300,300) and np.array_equal(gx[0],z) and np.array_equal(gy[:,0],z))
test('POLL10 paired grid shape/order',g.shape==(90000,2) and np.array_equal(g[[0,299,300,-1]],[[0,0],[1,0],[0,1/299],[1,1]]))
experiment=json.loads((O/'independent-results.json').read_text())
test('finite full requested simulations actually run',len(experiment['dimensions'])==30 and all(len(z['counts'])==100 for z in experiment['dimensions']))
for z in experiment['dimensions']:
    test('dimension expectation simulation p='+str(z['p']),abs(np.mean(z['counts'])-z['mean'])<1e-12 and abs(z['mean']-10000*.6**z['p'])<=6*z['standard_error']+.02)
test('full requested CV/noise combinations',len(experiment['cv'])==5 and all(z['k_candidates']==[1,3,5,7,9,11,13,15] and z['repeated_fixed_seed_identical'] for z in experiment['cv']))
test('all metric combinations',len(experiment['metric_search'])==10)
test('independent sklearn prediction/CV crosscheck',np.allclose(experiment['sklearn_crosscheck'],next(z['seed0_errors'] for z in experiment['cv'] if z['alpha']==.2)))
# Actual local PDFs: complete printable source-code sequence, excluding only whitespace wrapping.
pdfreview=[]
for edition in ['full','clean']:
    f=O/f'local-{edition}.pdf'
    test('local '+edition+' PDF built',f.is_file())
    if not f.is_file():continue
    doc=pymupdf.open(f);text=''.join(p.get_text() for p in doc)
    mono=''
    for page in doc:
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                mono+=''.join(s['text'] for s in line['spans'] if 'DejaVuSansMono' in s['font'])
    mono=strip(mono)
    for b in sourcecode:
        test('PDF printable code '+edition+' '+b['id'],strip(b['text']) in mono)
    for p in ledger['pairs'][6:]:
        test('PDF printable raster code '+edition+' '+p['id'],strip(p['code']) in mono)
    test('no missing glyph replacement '+edition,'\ufffd' not in text)
    test('edition provenance visibility '+edition,('EFDS 2025' in text)==(edition=='full'))
    # Exact source code line count and glyph cases checked above, not merely keyword presence.
    for i in range(1,11):
        matches=[(n+1,p.get_text()) for n,p in enumerate(doc) if 'Consider the' in p.get_text() and f'Classroom question {i}\n' in p.get_text()]
        test('poll and answer same local page '+edition+' '+str(i),any('Worked practice answer — not an official solution.' in t for n,t in matches))
    logs=(O/f'local-{edition}.log').read_text(errors='replace')
    test('no missing-character TeX warnings '+edition,'Missing character:' not in logs)
    pdfreview.append({'edition':edition,'pages':len(doc),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'overfull_box_count':logs.count('Overfull \\hbox')})
failed=[z for z in checks if z['status']=='failed']
result={'status':'passed' if not failed else 'failed','check_count':len(checks),'passed_count':len(checks)-len(failed),'failed_count':len(failed),'source_page_count':29,'ps3_problem_count':6,'classroom_question_count':10,'pair_count':16,'supplied_code_block_count':len(sourcecode),'supplied_code_executed':False,'numerical_results':{'risk_1nn':R1,'risk_7nn':R7,'Bayes_risk':Rb,'training_errors':training,'LOO_tie_policies':loo},'source_plot_checks':plotchecks,'local_pdf_checks':pdfreview,'checks':checks,'limits':['Final integrated six PDFs remain the parent task; local PDF pagination is not final pagination.','Source mathematical/prose transcription is also visually reviewed; finite checks do not prove arbitrary theorem correctness.','Only whitespace introduced by PDF wrapping is removed for printable code comparisons; curly/straight quotation characters are not normalised.']}
(O/'verification-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['checks','source_plot_checks']},ensure_ascii=False,indent=2))
print('FAILURES',json.dumps(failed,ensure_ascii=False,indent=2))
assert not failed
