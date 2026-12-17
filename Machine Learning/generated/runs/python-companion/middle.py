from first import *
start(4,'How local should a prediction be?','26–29 October · PS3 · Lecture 3 cross-validation algorithm')
md('''### Find neighbours, then vote
The rows are training points. Subtract one query by broadcasting, then reduce across features to obtain one distance per row. Compare k=1, 3 and 5. The nearest point is (1,1). An exact match gets all the weight in the inverse-distance version; ties in unweighted votes here favour zero. A vote share measures agreement, not a calibrated probability.''')
py('''def vote(X,y,q,k=3,p=2,weighted=False):
    d = np.linalg.norm(X-q,ord=p,axis=1)
    idx = np.argsort(d,kind='stable')[:k]
    w = np.ones(k)
    if weighted:
        w = (d[idx]==0).astype(float) if d[idx[0]]==0 else 1/d[idx]
    share = np.average(y[idx],weights=w)
    return int(share>.5),max(share,1-share),idx
X0=np.array([[0,1],[1,1],[1,0],[4,4],[5,5],[5,4]])
y0=np.array([0,0,0,1,1,1])
for k in (1,3,5): print(k, vote(X0,y0,[2,2],k))
print('Exact match:',vote(X0,y0,[4,4],5,1,True))''')
md('''### A noisy customer boundary
In the supplied generator the success probability is one below the shifted curve and α elsewhere. It does **not** independently flip every label with probability α. First set aside test observations. Within training data each observation gets an out-of-fold prediction from neighbours that exclude it. Choose k using the mean of these held-out losses, then evaluate once on the reserved test set.''')
py('''rng = np.random.default_rng(4)
X = rng.random((400,2)); alpha = .1
boundary = lambda v: 1/3 + np.sin(3*np.pi*v)/4 + v/4
probs = np.maximum((X[:,1]<boundary(X[:,0])-alpha).astype(float),alpha)
y = (rng.random(len(X))<probs).astype(int)
tr,te=train_test_split(np.arange(len(y)),test_size=.25,random_state=11)
def predict_knn(fit,queries,k):
    return np.array([vote(X[fit],y[fit],q,k)[0] for q in queries])
folds = list(KFold(5,shuffle=True,random_state=1).split(tr))
losses={}
for k in [1,3,5,7,9]:
    errors=np.empty(len(tr))
    for a,b in folds:
        errors[b]=predict_knn(tr[a],X[tr[b]],k)!=y[tr[b]]
    losses[k]=errors.mean()
k_best=min(losses,key=losses.get)
print('Validation error',pd.Series(losses).round(3).to_dict())
print('Chosen k:',k_best,'· test error:',np.mean(predict_knn(tr,X[te],k_best)!=y[te]))
xx,yy=np.meshgrid(*[np.linspace(0,1,55)]*2)
fig,axes=plt.subplots(1,2,figsize=(9,3.7))
for ax,k in zip(axes,[1,5]):
    region=predict_knn(tr,np.c_[xx.ravel(),yy.ravel()],k).reshape(xx.shape)
    ax.contourf(xx,yy,region,alpha=.23,cmap='coolwarm')
    ax.scatter(*X[tr].T,c=y[tr],s=9,cmap='coolwarm')
    ax.plot(xx[0],boundary(xx[0])-alpha,color='black',ls='--');ax.set_title(f'k = {k}')
plt.tight_layout();plt.show()''')
md('''The black line is the change in the generating probability. Small isolated regions around contrary labels can disappear when k grows. Bigger k also smooths genuine bends, so it need not always win.

### Fill in the missing model comparison
The handout sketches a grid over distance and weighting. A table indexed only by k and weight silently averages over the distance choices. Keep both column labels instead. Use the same training folds as above and check that the uniform Euclidean column reproduces the earlier result. The held-out test score already belongs to the original choice, so do not use it to tune this extension.''')
py('''def compare_neighbours(k,p,weighted):
    wrong=0
    for a,b in folds:
        fit=tr[a]
        guesses=[vote(X[fit],y[fit],q,k,p,weighted)[0] for q in X[tr[b]]]
        wrong+=np.count_nonzero(guesses!=y[tr[b]])
    return wrong/len(tr)
grid_results=pd.DataFrame({(metric,weight):[compare_neighbours(k,p,weighted) for k in losses]
                          for metric,p in [('L1',1),('L2',2)]
                          for weight,weighted in [('Uniform',False),('Inverse',True)]},index=list(losses))
grid_results.index.name='k'
assert np.allclose(grid_results['L2','Uniform'],list(losses.values()))
display(grid_results.round(3))''')
md('''Read across a row to isolate a change in distance or weighting. At k=1, weighting cannot overturn the vote of the only neighbour. A tie in distance is resolved by the stable row ordering in the teaching function.

### Why dimension matters
For a uniform point in the unit cube, an infinity-norm ball of radius 0.1 about the centre occupies a fraction 0.2ᵈ. The L1 ball lies inside it: a small **sum** of deviations implies a small **maximum**. Compare expected counts with actual draws.''')
py('''for d in [1,2,5,10]:
    offsets=np.abs(rng.random((10000,d))-.5)
    counts=[np.count_nonzero(v<=.1) for v in (offsets.sum(1),offsets.max(1))]
    print(d,'dimensions: L1, L∞',counts,'· expected L∞',f'{10000*.2**d:.4g}')''')
notes('Week_4',[(range(9),'Neighbour mechanics. Compute distances, sort row indices and vote on their labels; a weight changes influence, not membership.'),(range(9,14),'Noisy boundary. Generate coordinates and Bernoulli labels, then count neighbour agreement over query locations.'),(range(14,21),'Held-out loss. Refit inside each fold; flatten the mesh to predict, then restore grid shape to plot.'),(range(21,24),'Neighbour scarcity. Count points satisfying the radius condition and average across new samples.'),([24],'Study implementation. A deterministic tie convention makes the worked classifier reproducible.'),(range(25,35),'Classroom trace. Distinguish a feature column, label vector, validation indices and flattened query grid.')])
start(5,'What is an optimisation step doing?','2–5 November · PS4 and Lecture 5')
md('''### From a scalar quadratic to a regression
For f(x) = ½(x−2)²+3, subtracting η(x−2) multiplies the remaining distance to 2 by 1−η. Predict which curve will oscillate. Newton divides by the curvature, here one. A full Newton step reaches the minimum immediately for a strictly convex quadratic with an invertible Hessian.''')
py('''for rate in [.01,.5,1.5,2.05]:
    x=3.; path=[x]
    for _ in range(20):
        x -= rate*(x-2); path.append(x)
    plt.plot(path,label=f'η = {rate}')
plt.axhline(2,color='k',ls=':');plt.xlabel('Update');plt.ylabel('x');plt.legend(ncol=2);plt.show()''')
md('''### Full batch, Newton and mini-batch
Use half the mean squared residual as the objective. Its gradient is Xᵀ(Xb−y)/n and Hessian XᵀX/n. The PS4 code divides a squared sum by the number of **columns**; that rescales gradient steps without changing the minimiser. A short last mini-batch must use its own length. One epoch sees every row once, not necessarily one update.''')
py('''rng=np.random.default_rng(5)
X=rng.random((100,10)); y=X@np.arange(1,11)+rng.normal(size=100)
ols=np.linalg.lstsq(X,y,rcond=None)[0]
H=X.T@X/len(X); g0=-X.T@y/len(X)
assert np.allclose(-np.linalg.solve(H,g0),ols)
def train(batch,epochs=90):
    b=np.zeros(X.shape[1]); history=[]
    rg=np.random.default_rng(5)
    for epoch in range(epochs):
        order=rg.permutation(len(y))
        for i in range(0,len(y),batch):
            idx=order[i:i+batch]; xb=X[idx]; yb=y[idx]
            grad=xb.T@(xb@b-yb)/len(idx)
            b -= .12/(1+epoch/25)*grad
        history.append(np.mean((X@b-y)**2))
    return history
for size in (1,10,100):plt.semilogy(train(size),label=f'Batch {size}')
plt.axhline(np.mean((X@ols-y)**2),ls=':',color='k',label='OLS')
plt.xlabel('Epoch');plt.ylabel('Training MSE (log scale)');plt.legend();plt.show()''')
md('''### Why can LASSO set a coefficient exactly to zero?
Standardise the columns and centre the response so that the intercept is not penalised. For each coordinate form a partial residual by putting its own contribution back. The LASSO threshold applies to a signed inner product, not to a fitted response. The Ridge update shrinks smoothly instead. Both use a loss divided by 2n and penalty 0.25 in this comparison.''')
py('''Z=(X-X.mean(0))/X.std(0); target=y-y.mean(); lam=.25
ridge=np.linalg.solve(Z.T@Z/len(y)+lam*np.eye(Z.shape[1]),Z.T@target/len(y))
b=np.zeros(Z.shape[1])
for sweep in range(500):
    prev=b.copy()
    for j,col in enumerate(Z.T):
        residual=target-Z@b+col*b[j]
        u=col@residual/len(y)
        b[j]=np.sign(u)*max(abs(u)-lam,0)/(col@col/len(y))
    if np.max(np.abs(b-prev))<1e-10: break
score=Z.T@(target-Z@b)/len(y)
assert np.all(np.abs(score)<=lam+1e-7)
assert np.allclose(score[b!=0],lam*np.sign(b[b!=0]))
print(pd.DataFrame({'Ridge':ridge,'LASSO':b}).round(3).T)''')
md('''**PS5 bonus.** For the unnormalised half-sum objective, replace the common threshold by the coordinate's λⱼ and remove both divisions by n. A safe screening bound strictly below λⱼ certifies zero; equality does not certify a nonzero coefficient.''')
notes('Week_5',[(range(2),'Scalar descent. Read the derivative sign and check that each update uses the old value.'),(range(2,6),'Compare optimisers. The Hessian is constant in OLS; damping a Newton step changes its speed.'),(range(6,15),'Data generation. Watch for a seed inside a function that recreates the same design on every call.'),(range(15,19),'Stopping and memory. Trim unused objective entries and distinguish a distance-to-solution criterion from a gradient criterion.')])
start(6,'When should learning stop?','9–12 November · Tutorial 6 · PS5')
md('''### Validation is a decision, not a plotting convention
The handout refers to `ps6p2.csv`, which is not in the uploaded tutorial materials. The live demonstration deliberately simulates 30 regressors and an intercept; it does not claim to reproduce that CSV. Use a fixed 20% validation sample. Evaluate **after** each update, remember the best weights by copy and tolerate two misses. Zero skipped steps means one update per evaluation, not an empty loop.''')
py('''def early_stopping(X,y,update_step_fn,error_fn,theta0,patience=2,
                   eval_steps=1,val_fraction=.2,maxiter=2000,random_state=0):
    fit,val=train_test_split(np.arange(len(y)),test_size=val_fraction,random_state=random_state)
    theta=theta0.copy(); best=theta.copy(); best_val=np.inf; misses=0; trace=[]
    for k in range(maxiter):
        for _ in range(eval_steps): theta=update_step_fn(theta,X[fit],y[fit])
        tr,va=[error_fn(theta,X[i],y[i]) for i in [fit,val]]
        trace.append((tr,va))
        if va < best_val:
            best,best_val,misses=theta.copy(),va,0
        else:
            misses+=1
            if misses>=patience: break
    return best,np.array(trace)

def update(b,A,v): return b-.09*A.T@(A@b-v)/len(v)
def mse(b,A,v): return np.mean((A@b-v)**2)
rng=np.random.default_rng(6)
A=np.c_[np.ones(300),rng.normal(size=(300,30))]; v=A@rng.normal(size=31)+rng.normal(size=300)
fig,axes=plt.subplots(1,2,figsize=(10,3.2))
for ax,n in zip(axes,[31,300]):
    best,hist=early_stopping(A[:n],v[:n],update,mse,np.zeros(31))
    ax.semilogy(np.arange(1,len(hist)+1),hist);ax.axvline(1+hist[:,1].argmin(),ls=':',c='k')
    ax.set(xlabel='Update',ylabel='MSE',title=f'{n} rows before splitting');ax.legend(['Train','Validation','Best'])
plt.tight_layout();plt.show()''')
md('''At 31 rows the fit split has fewer observations than coefficients. Many training solutions may exist. The vertical line marks the saved state, not the final iteration. The source has a missing initial vector and a clipped line; here the initial vector and split are explicit.

### Is early stopping just Ridge?
Use the same fitting rows for all three estimates. In an eigen-direction with curvature s, gradient descent starting at zero keeps a fraction 1−(1−ηs)ᵏ of the least-squares fit after k steps. Ridge keeps s/(s+λ). Both shrink low-curvature directions. Matching their slopes near s=0 suggests λ≈1/(ηk), but the two functions are different. Count steps to the **best** iterate, not the extra patience steps. To match the solution sheet, this experiment penalises the intercept too.''')
py('''def ridge_path(A,v):
    fit,val=train_test_split(np.arange(len(v)),test_size=.2,random_state=0)
    B,t=A[fit],v[fit]
    es,path=early_stopping(A,v,update,mse,np.zeros(B.shape[1]))
    k=int(path[:,1].argmin()+1)
    penalty=1/(.09*k)
    ridge=np.linalg.solve(B.T@B/len(t)+penalty*np.eye(B.shape[1]), B.T@t/len(t))
    ols=np.linalg.lstsq(B,t,rcond=None)[0]
    fits={'Minimum-norm OLS':ols,'Early stop':es,'Ridge approximation':ridge}
    print('Total rows:',len(v),'· best step:',k,'· suggested penalty:',round(penalty,4))
    assert np.isclose(mse(es,A[val],v[val]),path[:,1].min())
    return pd.DataFrame({name:[mse(b,B,t),mse(b,A[val],v[val]),np.linalg.norm(b-es)]
                         for name,b in fits.items()},index=['Training MSE','Validation MSE','Distance to stopped fit'])
for n in (31,300):display(ridge_path(A[:n],v[:n]).round(4))''')
md('''A zero training error does not imply zero prediction error. The distance row checks how closely Ridge reproduces the **coefficients**; the other rows compare the resulting predictions. Validation was used to stop, so it is not an untouched test sample.''')
with pymupdf.open(next(T.glob('*_06/PS5_sol*.pdf'))) as d:
 for j in [6,7,8]:
  import subprocess
  s=subprocess.check_output(['pdftotext','-layout','-f',str(j),'-l',str(j),d.name,'-']).decode()
  if j<8:s=s[s.index('import numpy'):]
  else:s=s.split('This is the output')[0]
  s=re.sub(r'\n\s*\d+\s*$','',s)
  ref(f'PS5 · supplied early stopping · p. {j}',s,['Keep an independent copy of the best iterate. The split line is truncated in the printed source.','OLS and Ridge comparison. The external file is absent and beta0 needs initialising; see the live demonstration.','Plot both curves. The title is cut off in the PDF. The two calls use different sample sizes.'][j-6])
ref('PS5 · shape and noise · Tutorial 6 pp. 6–7', '''import numpy as np
import matplotlib.pyplot as plt

def generate_sample(n=30, seed=None):
    rng = np.random.default_rng(seed)
    X = rng.uniform(0, 2*np.pi, n)
    U = rng.normal(0, 0.2,n)
    Y = np.sin(X) + U
    return X, Y''','The two polls use the same code. The noise here has variance 0.04 because NumPy takes the standard deviation as its second parameter. Both X and Y have shape (n,). Calling X.shape() attempts to call a tuple. Reshaping with (-1,1) gives (n,1).')
ref('PS5 · polynomial fit · Tutorial 6 p. 8','''def polynomial_regression(X,Y,d):
    X_poly = polynomial_regression_matrix(X,d)
    beta_hat = np.linalg.lstsq(X_poly, Y, rcond=None)[0]
    return beta_hat''','Use the polynomial design, not the original feature vector. The first return value is the fitted coefficient vector. Solving a full-rank Gram system avoids an explicit inverse but is not more stable than working on the design directly.')
md('''### Can degree n−1 interpolate all n observations?
For distinct inputs the square Vandermonde system is invertible in exact arithmetic. In floating point the high powers can make the system nearly singular. `lstsq` works directly on the design; solving the normal equations squares the condition number. Scale x to [−1,1] first. The handout writes N(sin(x), 0.2); some supplied cells treat 0.2 as the standard deviation and others as the variance. Here the **variance** is 0.2 throughout. `X.shape` is an attribute, not a function.''')
py('''def generate_sample(n=30,seed=42):
    rng=np.random.default_rng(seed); x=rng.uniform(0,2*np.pi,n)
    return x,np.sin(x)+rng.normal(0,np.sqrt(.2),n)
def poly(x,d): return np.vander(np.asarray(x)/np.pi-1,d+1,increasing=True)
def polynomial_regression(x,y,d):return np.linalg.lstsq(poly(x,d),y,rcond=None)[0]
grid=np.linspace(0,2*np.pi,301)
fig,axes=plt.subplots(1,2,figsize=(10,3.7))
for ax,n in zip(axes,[30,10]):
    x,y=generate_sample(n);ax.scatter(x,y,s=15);ax.plot(grid,np.sin(grid),'k--',label='Truth')
    for degree in [0,1,2,3,n-1]:
        coeff=polynomial_regression(x,y,degree)
        ax.plot(grid,poly(grid,degree)@coeff,label=str(degree))
    print(n,'rows · last degree: training MSE',mse(coeff,poly(x,n-1),y))
    ax.set(title=f'n = {n} · zoomed to ±3',ylim=(-3,3),xlabel='x');ax.legend(ncol=3,fontsize=8)
plt.tight_layout();plt.show()''')
md('''The degree-29 curve is clipped for display, not for fitting. In this draw the training error is visibly nonzero even though exact interpolation is mathematically possible. The numerical solver discards directions with singular values below its tolerance. The smaller system comes much closer to exact interpolation. Neither calculation promises small errors between observations.

### Three ways to choose a degree
At 1.7, repeated datasets let us split prediction risk into squared bias, variance and fresh noise. This is pointwise, whereas three-fold validation averages across held-out x values. The optimism correction adds twice the noise variance times effective rank divided by sample size under the fixed-design linear-model assumptions. Use the full PS5 grid and 1,000 samples per degree. Starting each degree with the same seeds makes the comparison paired. Look at the vertical **log scale**: high powers can produce enormous prediction errors.''')
py('''x,y=generate_sample();degrees=np.arange(len(x)); stats=[]
folds=list(KFold(3,shuffle=True,random_state=1).split(x))
for d in degrees:
    preds=[]
    for rep in range(1000):
        xr,yr=generate_sample(seed=500+rep)
        preds.append((poly([1.7],d)@polynomial_regression(xr,yr,d)).item())
    bias2=(np.mean(preds)-np.sin(1.7))**2; var=np.var(preds)
    cv=np.mean([mse(polynomial_regression(x[i],y[i],d),poly(x[j],d),y[j]) for i,j in folds])
    train=mse(polynomial_regression(x,y,d),poly(x,d),y)
    stats.append([bias2,var,bias2+var+.2,cv,train+.4*np.linalg.matrix_rank(poly(x,d))/len(x)])
risktable=pd.DataFrame(stats,columns=['Bias²','Variance','Point MSE','CV','Corrected'])
print('Minimum by criterion:',risktable.iloc[:,2:].idxmin().to_dict())
risktable.plot(logy=True,marker='o'); plt.xlabel('Polynomial degree');plt.ylabel('Loss component (log scale)');plt.show()''')
md('''Weierstrass guarantees uniform approximation on the compact interval, not that this noisy fit is accurate. On the entire positive half-line every nonconstant polynomial is unbounded while sine stays bounded. A constant cannot get arbitrarily close to both 1 and −1.''')
nbsource(next(T.glob('*_06/*.ipynb')),['Draw the sample. The initial noise argument is a standard deviation.','Sort for plotting. Sorting must use the same permutation for response and feature.','Compare degrees. A flexible fit can oscillate severely between observations.','Ten observations. Separate interpolation error from prediction error.','Repeated-sample risk. Evaluate at the fixed target before averaging over replications.','Optimism. The correction assumes the stated effective degrees of freedom.','K-fold error. Refit each transformation and model inside training folds.','Mini-batch SGD. The learning rate decays per step, not per epoch; compare with the Week 5 experiment.'])
start(7,'Inference after selecting a model','16–19 November · Tutorial 7 · PS6')
md('''### Trace the confidence-interval bug
This transcription from PS6 Q2 restores mathematical typography to Python. The design has p columns including an intercept. The diagonal of the inverse Gram matrix times the known variance gives coefficient variances. `cv` counts how often each interval contains the corresponding true coefficient. It is not cross-validation. Predict both outputs before running.''')
ps6fun='''import numpy as np
from numpy.linalg import inv

np.random.seed(0)

def fun(n=100,p=3,S=5000,sigma=1,alpha=.05):
    X=np.c_[np.ones(n),np.random.randn(n,p-1)]
    Gi=inv(X.T@X)
    b=np.arange(1,p+1)
    cv=np.zeros(p)

    for _ in range(S):
        y=X@b+sigma*np.random.randn(n)
        bh=Gi@X.T@y
        se=np.sqrt(np.diag(Gi))*sigma
        cl=bh-1.96*se
        ch=bh+1.96*se
        cv+=(b>=cl) & (b<=ch)

    return cv/S

print(fun(alpha=.05))
print(fun(alpha=.01))'''
ref('PS6 · Q2 · Tutorial 7 · exam-style listing',ps6fun,'The blank lines preserve the line references from the worksheet. Look for the parameter that is accepted but never used. Does the expression at line 18 compare the random interval with the estimate or with the truth?')
py(ps6fun+'''
print('Critical values if alpha were used:',norm.ppf(1-np.array([.05,.01])/2))''')
md('''The function never uses `alpha`. Both calls target about 95% coverage, even though the draws differ. Replace 1.96 by `norm.ppf(1-alpha/2)` on **both** sides. The normal quantile is appropriate here because σ is known and errors are normal.

### Recheck the fix on identical simulations
The seed before `fun` makes the sequence reproducible, not identical across consecutive calls. The design stays fixed inside a call. Each column of the matrix below is one simulated y of length n. The coefficient vector, standard errors and final coverage vector each have length p. Compare the true b against the interval: checking whether the estimate falls inside its own symmetric interval would always succeed.''')
py('''def corrected_coverage(alpha,n=100,p=3,S=5000,sigma=1):
    gen=np.random.default_rng(7)
    X=np.c_[np.ones(n),gen.normal(size=(n,p-1))]
    b=np.arange(1,p+1)
    responses=(X@b)[:,None]+sigma*gen.normal(size=(n,S))
    estimates=np.linalg.solve(X.T@X,X.T@responses)
    se=sigma*np.sqrt(np.diag(np.linalg.inv(X.T@X)))
    width=norm.ppf(1-alpha/2)*se[:,None]
    return (np.abs(estimates-b[:,None])<=width).mean(axis=1)
cover95=corrected_coverage(.05);cover99=corrected_coverage(.01)
print('95%:',cover95,'· 99%:',cover99)
assert np.all(cover99>=cover95)''')
md('''With the same draws, every interval that covered before still covers after widening. That is a stronger diagnostic than expecting the observed proportions to equal their nominal levels exactly.

### Why a seemingly small omitted variable matters
In the PS6 experiment x₁=x₂+v, Var(v)=0.1, and y=2x₁+β₂x₂+u. The restricted fit omits x₂, the full fit keeps it and the pretest decides using the t-statistic for x₂. As β₂=3/√n shrinks, its omitted-variable bias shrinks too, but so does the standard error. This is why a naïve interval can keep missing its target.''')
py('''def selection(n,beta2,S=250):
    rng=np.random.default_rng(700+n); rows=[]
    for _ in range(S):
        z=rng.normal(size=n); x=z+rng.normal(0,np.sqrt(.1),n)
        y=2*x+beta2*z+rng.normal(size=n)
        def fit(A):
            invG=np.linalg.inv(A.T@A); b=invG@A.T@y
            return b,np.sqrt(np.diag(invG)*np.sum((y-A@b)**2)/(n-A.shape[1]))
        full=fit(np.c_[np.ones(n),x,z]); short=fit(np.c_[np.ones(n),x])
        keep=abs(full[0][2]/full[1][2])>student_t.ppf(.975,n-3)
        for label,(coef,se) in zip(['Full','Restricted','Pretest'],[full,short,full if keep else short]):
            rows.append((label,coef[1],float(abs(coef[1]-2)<=1.96*se[1]),3.92*se[1],float(keep)))
    frame=pd.DataFrame(rows,columns=['Model','b','Covered','Length','Keep control'])
    return frame.groupby('Model').agg(mean=('b','mean'),variance=('b','var'),coverage=('Covered','mean'),length=('Length','mean'),keep_rate=('Keep control','mean'))
for n in (100,1000):
    print('n =',n,'· keep_rate refers to the pretest decision');display(selection(n,3/np.sqrt(n)).round(3))
grid=np.linspace(-.8,.8,21)
curves=pd.DataFrame([selection(100,b,120).coverage for b in grid],index=grid)
curves[['Full','Pretest']].plot();plt.axhline(.95,color='k',ls=':');plt.xlabel('Control coefficient');plt.ylabel('Fraction covering 2');plt.show()''')
md('''The coverage dip is a repeated-sampling statement. The restricted fit is often more precise because x₁ and x₂ are strongly correlated. The pretest reports uncertainty as if the selected model had been fixed in advance. Near the decision threshold that is particularly misleading. The simulation is shorter than the original, so some variation is Monte Carlo noise.

### A separate double-ML example
The uploaded simulation compares pretesting and OLS. Here is an additional cross-fitted partially linear example using the nonlinear terms from PS6. Learn the two conditional means on other folds, not on the observation being residualised. Regress the held-out residual outcome on the held-out residual treatment. Conditional exogeneity, remaining treatment variation and suitably accurate nuisance estimates still matter.''')
py('''rng=np.random.default_rng(71);n=1500;z=rng.normal(size=n)
D=z+.4*z**2+.02*z**5+rng.normal(0,np.sqrt(.1),n)
Y=2*D+z+.6*z**2+np.sin(z)+rng.normal(size=n)
F=np.c_[np.ones(n),z,z**2,z**5,np.sin(z)]
res=np.empty((n,2)); joint=np.c_[Y,D]
for train,test in KFold(5,shuffle=True,random_state=7).split(F):
    nuisance=np.linalg.lstsq(F[train],joint[train],rcond=None)[0]
    res[test]=joint[test]-F[test]@nuisance
ry,rd=res.T
print('Raw slope:',np.polyfit(D,Y,1)[0],'· residual slope:',rd@ry/(rd@rd),'· target: 2')''')
nbsource(next(T.glob('*_07/*.ipynb')),['Imports. Keep linear regression distinct from interval construction.','Generate confounding. The shared component induces correlation between regressors.','Estimate and test. The restricted fit drops the second regressor. The full-model t statistic decides which result to report.','Local alternatives. Track both interval length and coverage over independently generated samples.','Coverage grid. Hold n fixed and vary the omitted effect to see where pretesting fails.'])
