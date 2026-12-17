from pathlib import Path
import sys,importlib.util,json
O=Path(__file__).resolve().parent
sys.path.insert(0,str(O/'vendor'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
spec=importlib.util.spec_from_file_location('checks',O/'independent-checks.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
figdir=O/'figures';figdir.mkdir(exist_ok=True)
rng=np.random.default_rng(20261029)
X=rng.random((100,2));U=rng.random(100)
y=m.sample_labels(X,.2,U)
t=np.linspace(0,1,200);xx,yy=np.meshgrid(t,t)
grid=np.column_stack([xx.ravel(),yy.ravel()])
rows=[];predictions={};confidences={}
fig,axes=plt.subplots(2,2,figsize=(10,8),layout='constrained')
for ax,k in zip(axes.ravel(),[1,3,5,10]):
    pred,conf=m.classify(X,y,grid,k)
    predictions[k]=pred;confidences[k]=conf
    ax.scatter(grid[:,0],grid[:,1],c=pred,s=1,alpha=.2,cmap='coolwarm',vmin=0,vmax=1)
    ax.scatter(X[:,0],X[:,1],c=y,s=18,edgecolors='black',linewidths=.3,cmap='coolwarm',vmin=0,vmax=1)
    ax.plot(t,m.boundary(t),'k--',lw=1,label='nominal f')
    ax.plot(t,m.boundary(t)-.2,'g-',lw=1,label='transition f-alpha')
    ax.set(xlabel='X1',ylabel='X2',title=f'Supplementary k={k}, alpha=.2',xlim=(0,1),ylim=(0,1))
    ax.legend(fontsize=7)
    eta=m.probabilities(grid,.2)
    rows.append({'k':k,'grid_mean_population_risk':float(np.mean(np.where(pred==0,eta,1-eta)))})
fig.savefig(figdir/'supplementary-boundaries.png',dpi=150);plt.close(fig)
fig,ax=plt.subplots(figsize=(6,4),layout='constrained')
im=ax.pcolormesh(xx,yy,confidences[5].reshape(200,200),cmap='viridis',vmin=0,vmax=1,shading='auto')
fig.colorbar(im,ax=ax,label='class-1 vote proportion')
ax.scatter(X[:,0],X[:,1],c=y,s=10,edgecolors='white',linewidths=.3,cmap='coolwarm')
ax.set(title='Supplementary k=5 vote proportions',xlabel='X1',ylabel='X2')
fig.savefig(figdir/'supplementary-confidence.png',dpi=150);plt.close(fig)
ks=[1,3,5,7,9,11,13,15];alphas=[0,.1,.2,.3,.4]
cv=[];fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
fig2,axs=plt.subplots(2,3,figsize=(11,7),layout='constrained')
for a,ax2 in zip(alphas,axs.ravel()):
    ya=m.sample_labels(X,a,U)
    e0=[m.cv_error(X,ya,k,seed=0) for k in ks]
    e0_repeat=[m.cv_error(X,ya,k,seed=0) for k in ks]
    e1=[m.cv_error(X,ya,k,seed=1) for k in ks]
    assert e0==e0_repeat
    best=min(zip(e0,ks))[1]
    cv.append({'alpha':a,'k_candidates':ks,'seed0_errors':e0,'seed1_errors':e1,'repeated_fixed_seed_identical':True,'selected_k':best})
    ax.plot(ks,e0,marker='o',label=f'alpha={a}, seed0')
    if a==.2:ax.plot(ks,e1,'k--',label='alpha=.2, seed1')
    pr,_=m.classify(X,ya,grid,best)
    ax2.pcolormesh(xx,yy,pr.reshape(200,200),cmap='coolwarm',vmin=0,vmax=1,shading='auto',alpha=.3)
    ax2.scatter(X[:,0],X[:,1],c=ya,s=8,cmap='coolwarm',edgecolors='k',linewidths=.2)
    ax2.plot(t,m.boundary(t)-a,'g-',lw=1)
    ax2.set(title=f'alpha={a}; selected k={best}',xlabel='X1',ylabel='X2',ylim=(0,1))
axs.ravel()[-1].axis('off')
ax.set(xlabel='k',ylabel='5-fold validation error',title='Supplementary CV: fixed features/uniforms; changed noise')
ax.legend(fontsize=7);ax.grid(alpha=.2)
fig.savefig(figdir/'supplementary-cv.png',dpi=150);plt.close(fig)
fig2.savefig(figdir/'supplementary-best-boundaries.png',dpi=150);plt.close(fig2)
metrics=[]
for k in [1,3,5,7,9]:
    for name,p in [('euclidean',2),('manhattan',1)]:
        metrics.append({'k':k,'metric':name,'error':m.cv_error(X,y,k,seed=0,p=p)})
bestmetric=min(metrics,key=lambda z:(z['error'],z['k'],z['metric']))
# Compare against sklearn independently, with the identical authored fold assignment.
from sklearn.neighbors import KNeighborsClassifier
folds=np.array_split(np.random.default_rng(0).permutation(100),5)
reference=[]
for k in ks:
    fold_errors=[]
    for val in folds:
        train=np.setdiff1d(np.arange(100),val)
        classifier=KNeighborsClassifier(n_neighbors=k).fit(X[train],y[train])
        fold_errors.append(float(np.mean(classifier.predict(X[val])!=y[val])))
    reference.append(float(np.mean(fold_errors)))
assert np.allclose(reference,[r for r in cv if r['alpha']==.2][0]['seed0_errors'])
# Toy obligation: twelve labelled 2-D points, both classes, several k and visualisation.
Xt=np.array([[0,0],[0,1],[1,0],[1,1],[.5,.2],[.2,.5],[4,4],[4,5],[5,4],[5,5],[4.5,4.2],[4.2,4.5]])
yt=np.array([0]*6+[1]*6);qt=np.array([[.6,.6],[4.3,4.3],[2.5,2.5]])
fig,axes=plt.subplots(1,3,figsize=(9,3),layout='constrained')
toy=[]
for k,ax in zip([1,3,5],axes):
    pr,_=m.classify(Xt,yt,qt,k)
    toy.append({'k':k,'predictions':pr.tolist()})
    ax.scatter(Xt[:,0],Xt[:,1],c=yt,cmap='coolwarm',vmin=0,vmax=1)
    ax.scatter(qt[:,0],qt[:,1],c=pr,cmap='coolwarm',vmin=0,vmax=1,marker='*',s=100,edgecolors='k')
    ax.set(title=f'Supplementary toy k={k}',xlabel='X1',ylabel='X2')
fig.savefig(figdir/'supplementary-toy.png',dpi=150);plt.close(fig)
# Full finite requested high-dimensional experiment: 30*100*10000 vectors.
dims=[];drng=np.random.default_rng(6)
for p in range(1,31):
    mean,counts=m.average_neighbours(10000,p,100,drng)
    q=.6**p;expectation=10000*q;se=(10000*q*(1-q)/100)**.5
    dims.append({'p':p,'mean':mean,'expectation':expectation,'standard_error':se,'counts':counts})
    assert abs(mean-expectation)<=6*se+.02
fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
ax.plot(range(1,31),[z['mean'] for z in dims],'o',ms=3,label='100 actual repetitions, n=10000')
ax.plot(range(1,31),[z['expectation'] for z in dims],label='10000*(.6)^p')
ax.set(xlabel='Dimension p',ylabel='Mean count in linfinity radius .3',title='Supplementary: exact requested dimensionality experiment')
ax.legend();ax.grid(alpha=.2);fig.savefig(figdir/'supplementary-dimensions.png',dpi=150);plt.close(fig)
results={'status':'passed','seed':20261029,'dimension_seed':6,'population_grid_risks':rows,'cv':cv,'metric_search':metrics,'best_metric_combination':bestmetric,'sklearn_crosscheck':reference,'toy':toy,'dimensions':dims,'folds':[a.tolist() for a in folds]}
(O/'independent-results.json').write_text(json.dumps(results,indent=2))
tex=r'''\begin{center}\begin{tabular}{cc}\toprule
$k$ & Grid-averaged population error ($\alpha=.2$)\\\midrule
'''+''.join(f"{z['k']} & {z['grid_mean_population_risk']:.5f}\\\\\n" for z in rows)+r'''\bottomrule\end{tabular}\end{center}
These errors average $\eta(x)$ for a predicted zero and $1-\eta(x)$ for a predicted one over the fixed grid; they are quadrature estimates, not a separately sampled test error or an official answer.
\begin{center}\begin{tabular}{ccc}\toprule
$\alpha$ & Smallest CV-minimising $k$ (seed 0) & Minimum CV error\\\midrule
'''+''.join(f"{z['alpha']:.1f} & {z['selected_k']} & {min(z['seed0_errors']):.3f}\\\\\n" for z in cv)+r'''\bottomrule\end{tabular}\end{center}
Fixed-seed repetitions agree exactly. Changing the fold seed changes the estimates, and can alter the ranking. Tied minima are resolved by choosing the smallest $k$. These are run-specific results, not universal optimal values.

\textbf{Metric tuning ($\alpha=.2$, seed 0).}
\begin{center}\begin{tabular}{ccc}\toprule
$k$ & Euclidean error & Manhattan error\\\midrule
'''+''.join(f"{k} & {next(z['error'] for z in metrics if z['k']==k and z['metric']=='euclidean'):.3f} & {next(z['error'] for z in metrics if z['k']==k and z['metric']=='manhattan'):.3f}\\\\\n" for k in [1,3,5,7,9])+r'''\bottomrule\end{tabular}\end{center}
'''
tex+=f"The selected combination is $k={bestmetric['k']}$ with {bestmetric['metric']} distance (error {bestmetric['error']:.3f}). "
krange=max(z['error'] for z in metrics)-min(z['error'] for z in metrics)
metric_effect=max(abs(metrics[2*i]['error']-metrics[2*i+1]['error']) for i in range(5))
k_effect=max(max(z['error'] for z in metrics if z['metric']==name)-min(z['error'] for z in metrics if z['metric']==name) for name in ['euclidean','manhattan'])
tex+=f"For this run, the maximum error change across $k$ at a fixed metric is {k_effect:.3f}; the maximum metric change at a fixed $k$ is {metric_effect:.3f}. This comparison is sample- and fold-specific, not a general importance ranking.\n"
(O/'computed-results.tex').write_text(tex)
(O/'dimension-results.tex').write_text(r'''\begin{center}\begin{tabular}{rrr}\toprule
$p$ & Actual average count & Expected count\\\midrule
'''+''.join(f"{z['p']} & {z['mean']:.2f} & {z['expectation']:.6f}\\\\\n" for z in dims if z['p'] in [1,5,10,15,20,25,30])+r'''\bottomrule\end{tabular}\end{center}''')
print(json.dumps({'status':'passed','grid_risks':rows,'best_metric':bestmetric,'selected':[(z['alpha'],z['selected_k']) for z in cv],'dimension_checks':30,'sklearn_crosscheck':True},indent=2))
