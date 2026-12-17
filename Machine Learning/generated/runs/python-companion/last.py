from network import *
start(10,'Regret: how much is information worth?','7 December · Lecture 10 · Bandit programs')
md('''### Greedy versus optimism
For undiscounted rewards, expected regret is the sum of each arm’s mean gap times its expected pull count. An unlucky start can trap a greedy policy. With independent Bernoulli means 0.6 and 0.4, failure then success has probability 0.4 × 0.4. The good arm stays at zero and the other empirical average remains strictly positive. Ties could create other paths; this is a sufficient event. An upper confidence bonus instead rewards uncertainty.''')
py('''print('Greedy lock-in event:',.4*.4,'· regret lower bound at T=100:',.4*.4*.2*99)
for n2 in (4,9,16):
    means=np.array([7.,6.]);counts=np.array([10000,n2]);sd=np.array([5.,2.])
    B=means+2*sd/np.sqrt(counts)
    print('Arm 2 draws',n2,'· bounds',B,'· choose arm',1+B.argmax())''')
md('''### Explore then commit (ETC)
If the better arm has gap Δ over its competitor, the difference in independent normal sample means has variance (σ₁²+σ₂²)/S. The probability of ranking them incorrectly is the lower tail at zero. Each arm is tried S times, so commitment lasts T−2S periods. At S=T/2 there is no commitment cost.''')
py('''def etc(S,gap,T,sd1=1,sd2=1):
    p=norm.cdf(-np.sqrt(S)*gap/np.hypot(sd1,sd2))
    return gap*S,gap*(T-2*S)*p
S=np.arange(1,51);explore,exploit=etc(S,1,100,3,3)
total=explore+exploit;print('Best trials per arm:',S[total.argmin()],'· expected regret:',total.min())
for cost,label in zip([explore,exploit,total],['Exploration','Commitment','Total']):plt.plot(S,cost,label=label)
plt.xlabel('Trials per arm');plt.ylabel('Expected regret');plt.legend();plt.show()''')
md('''### Reproduce the comparison at a smaller simulation budget
Each array entry below represents one independent run. Pull both arms once. At each date add a bonus to each sample mean, then generate only the selected reward. Pull counts must sum to the horizon. Multiplying the count for arm 2 by Δ works because its mean is −Δ while arm 1 has mean zero. The ETC curves are exact; the UCB curves below use 400 runs on a shorter grid, not the 5,000 runs in the original.''')
py('''def ucb(delta,adaptive=False,T=1000,runs=400):
    rng=np.random.default_rng(42)
    n=np.ones((2,runs)); sums=rng.normal(size=n.shape); sums[1]-=delta
    idx=np.arange(runs)
    for t in range(3,T+1):
        log_term=np.log1p(t*np.log(t)**2) if adaptive else np.log(T**2)
        chosen=np.argmax(sums/n+np.sqrt(2*log_term/n),axis=0)
        sums[chosen,idx]+=rng.normal(size=runs)-delta*chosen
        n[chosen,idx]+=1
    assert np.all(n.sum(0)==T)
    return delta*n[1].mean()
gaps=np.linspace(.02,1,15)
for m in [25,50,75,100]:plt.plot(gaps,sum(etc(m,gaps,1000)),alpha=.65,label=f'ETC {m}')
bench=sum(etc(np.arange(1,501)[:,None],gaps,1000)).min(axis=0)
plt.plot(gaps,bench,'k:',label='Best ETC given gap')
for mode in (False,True):
    plt.plot(gaps,[ucb(g,mode) for g in gaps],lw=2,label='Time-varying UCB' if mode else 'Fixed UCB')
plt.xlabel('Reward gap');plt.ylabel('Expected regret');plt.legend(fontsize=8,ncol=2);plt.show()''')
md('''**Interpretation.** A tiny gap is hard to rank but a wrong choice costs little. A large gap makes extensive exploration needlessly expensive. The dotted benchmark knows the gap when choosing S; it is not a policy that can be used unchanged with unknown means. The simulation reuses seeds across policies for comparison, not within each trajectory.''')
source(next(L.glob('*_10/explore*.py')),'ETC. The scalar NormalDist CDF explains the explicit loop. Check the two cost terms against the vectorised version.')
source(next(L.glob('*_10/ucb*.py')),'UCB versus ETC. Compare the two log terms, boolean play mask and update of counts and reward sums. Only the ETC minimum searches every exploration length.')
start(11,'Midterm code: two plausible-looking mistakes','Midterm mocks 1 and 2 · coding sections')
md('''### Mock 1 · Does a larger S produce more information?
The supplied version seeds the generator inside the loop. Predict whether the first and second trials will differ. The live comparison keeps a single generator for independent draws, then deliberately resets it to reproduce the mistake. One sample repeated many times does not estimate repeated-sample risk.''')
py('''def js_vs_ols(mu,n=10,S=1000,seed=0,reset=False):
    rng=np.random.RandomState(seed);d=len(mu);loss=[]
    for _ in range(S):
        if reset:rng.seed(seed)
        avg=(mu+rng.normal(size=(n,d))).mean(0)
        js=max(0,1-(d-2)/(n*(avg@avg)))*avg
        loss.append([np.sum((avg-mu)**2),np.sum((js-mu)**2)])
    return np.mean(loss,0),np.std(loss,0)
for reset in [True,False]:
    risk,sd=js_vs_ols(np.ones(5),reset=reset)
    print('Reset each trial:',reset,'· mean losses:',risk,'· SD across trials:',sd)''')
notes('Mock_1',[([0,1],'Compare seed locations. Move the seed before the simulation loop, not before each draw.')])
md('''### Mock 2 · Which probability did we compute?
X is uniform on [0,1] and the success probability given X is X². Count successes where X<½. Dividing by **all** draws estimates the joint event, whose probability is the integral of x² from 0 to ½. Dividing by the number in the mask estimates the conditional probability. The numerator is identical.''')
py('''rng=np.random.RandomState(1); X=rng.rand(1_000_000); Y=rng.rand(len(X))<X**2
mask=X<.5
print('Joint:',Y[mask].sum()/len(X),'· target:',1/24)
print('Conditional:',Y[mask].mean(),'· target:',1/12)
assert np.isclose(Y[mask].mean()*mask.mean(),Y[mask].sum()/len(X))''')
notes('Mock_2',[([0,1,2],'Joint versus conditional. The filtered denominator rescales by the observed share below one half.')])
start(12,'Final exam: trace first, diagnose second','Final study guide pp. 2–5 · mock A and B pp. 6–7')
md('''The coding question is worth 30 marks. The guide allows about 33 minutes. Read the stated aim, annotate each shape, translate the update into a formula and test a boundary case. Keep the rest of this section covered if you want to attempt the papers first.

### A · Can the Ridge penalty optimise itself?
Here is the listing from the image on page 6. Identify the dimensions of `a` and `b`, the two gradients, the reason for projection and the stopping test. Predict the final penalty before running. The program is preserved as an exam example; the output is captured to avoid a hundred repetitive lines.''')
mocka='''import numpy as np

np.random.seed(0)
X = np.random.rand(100, 20)
y = 3 * X[:, 0] + 2 * X[:, 1] + np.random.normal(0, 1, 100)


def ro(X, y, b, a):
    return np.sum((y - X @ b)**2) + a * np.sum(b**2)


def g(X, y, b, a):
    return np.sum(b**2), -2 * X.T @ (y - X @ b) + 2 * a * b


def o(X, y, a0=1.0, b0=None, ss=1e-3, max_iter=10000, tol=1e-6):
    n_features = X.shape[1]
    b = b0 if b0 is not None else np.zeros(n_features)
    a = a0

    for i in range(max_iter):
        g_a, g_b = g(X, y, b, a)

        b -= ss * g_b
        a -= ss * g_a

        a = max(a, 0)

        if i % 100 == 0:
            print(f"iteration {i}: ro = {ro(X, y, b, a)}, a = {a}")

        if abs(g_a) < tol and np.linalg.norm(g_b) < tol:
            break

    return a,b,i

a_star, b_star, i_star = o(X,y)
print("a_star is:", a_star)
print("b_star is:", b_star)
print("i_star is:", i_star)'''
ref('Final A · original 40-line listing · manual transcription',mocka,'Read lines 24–27 together: both parameters descend, but only one is projected. The runnable cell keeps the same operations and collects the trace.')
py('from contextlib import redirect_stdout\n'+mocka.split('a_star, b_star, i_star =')[0]+'''trace=io.StringIO()
with redirect_stdout(trace):
    a_star,b_star,i_star=o(X,y)
print(trace.getvalue().splitlines()[0]);print(trace.getvalue().splitlines()[-1])
print('Penalty:',a_star,'· last index:',i_star,'· coefficients:',b_star)
print('Difference from OLS:',np.linalg.norm(b_star-np.linalg.lstsq(X,y,rcond=None)[0]))
assert a_star==0 and i_star==9999''')
md('''**Independent solution.** The seed fixes this design and noise. The coefficient vector has length 20. The scalar derivative with respect to a is the squared norm of b, which is never negative. The coefficient gradient is the residual gradient plus 2ab. `ss` scales the simultaneous steps. Projection keeps a feasible. With a nonzero fit, minimising this training objective over a ≥ 0 pushes a to zero, so the coefficients approach OLS. A positive raw derivative is consistent with a boundary optimum; the stopping test asks for both raw gradients to vanish and therefore runs to the cap. The last printed objective is at 9,900, not necessarily the last update. Instead, fit coefficients separately for each penalty and compare losses on data not used to fit them.''')
md('''The exact coefficient estimates and last printed objective depend on the realised noise. We can predict the OLS limit but not the realised values from the population slopes alone. In this run the objective printed at iteration 9,900 is about 89.93. It is a **sum** of squared residuals once the penalty vanishes, not a mean squared error. Now replace the training-only choice with a validation exercise.''')
py('''folds=list(KFold(5,shuffle=True,random_state=12).split(X))
def ridge_cv(a):
    errors=[]
    for tr,va in folds:
        b=np.linalg.solve(X[tr].T@X[tr]+a*np.eye(X.shape[1]),X[tr].T@y[tr])
        errors.extend((X[va]@b-y[va])**2)
    return np.mean(errors)
validation=pd.Series({a:ridge_cv(a) for a in [0,.1,.5,1,5,10]},name='Validation MSE')
print(validation)
print('Chosen penalty:',validation.idxmin())''')
md('''Read the smallest validation error, not the smallest penalty. A positive value can win here because the coefficients are fitted on one set of rows and scored on another. Keep the same folds for every candidate. A fresh test set would still be needed to evaluate the tuned model independently.

### B · Does a nominal 95% interval cover the selected arm?
Trace the loop when there are ten arms and E=5. At t=23 which arm is selected? Then read the actual calls: the default T inside `fun1` is overridden. This transcription preserves the supplied algorithm and converts print typography to Python. Check the initialisation, exploration, running update and which true mean enters the coverage comparison.''')
mockb='''import numpy as np
from scipy.stats import norm

def fun1(mu, sig=1.0, T=3000, E=5):
    m = np.zeros(len(mu))
    n = np.zeros(len(mu))
    for t in range(T):
        if t < E * len(mu):
            a = t % len(mu)
        else:
            a = np.argmax(m)
        n[a] += 1
        m[a] = m[a] + (np.random.normal(mu[a], sig)-m[a])/n[a]
    return m, n

def fun2(m, n, sig, alpha=0.05):
    astar = np.argmax(m)
    se = sig / np.sqrt(n[astar])
    z = norm.ppf(1 - alpha / 2.0)
    lo, hi = m[astar] - z * se, m[astar] + z * se
    return astar, lo, hi

def fun3(mu_vec, sigma=1.0, T=300, E=8, S=1000, s=1):
    np.random.seed(s)
    cov = np.zeros(1)
    for i in range(S):
        m, n = fun1(mu_vec, sig=sigma, T=T, E=E)
        astar, lo, hi = fun2(m, n, sigma, alpha=0.05)
        if (lo <= mu_vec[astar] <= hi):
            cov += 1/S
    return cov

K = 30
print("First result is ", fun3(3 * np.arange(K)))
print("Second result is ", fun3(np.zeros(K)))'''
assert len(mockb.splitlines())==35
ref('Final B · 35-line exam listing · normalised typography',mockb,'Use the line numbers in the paper with this version. Follow the arguments passed on lines 27 and 28, then identify the event being averaged on lines 29–30. The runnable copy below has additional whitespace for readability.')
py(mockb)
md('''**Independent solution.** `m` starts with one zero mean per arm; `n` contains the corresponding pull counts. With 100 periods the body runs 100 times. Initial exploration covers t=0,…,49, so t=23 plays zero-based arm 3. After incrementing its count, the chosen mean moves towards the new observation by one over that count. The later choice is recomputed after every observation: this is greedy after exploration, not an irrevocable commitment. More exploration stabilises the estimates but leaves fewer opportunities to exploit.

For the printed calls, 30 arms receive eight initial pulls each; 60 of 300 periods remain. The interval uses the usual known-SD normal standard error, σ/√n. `fun3` seeds once, simulates 1,000 histories and counts intervals containing the **selected arm’s true mean**, not the sample mean. In the first setting index 29 is overwhelmingly likely to win. In the second, every true mean is zero but the largest observed estimate is selected for being high. Both selection and adaptive sample sizes invalidate a naïve fixed-arm guarantee. The observed coverage gap is not evidence that a different normal quantile was used.

In this seeded run, the two coverage rates are **95.2% and 79.7%**. To see the distinction, imagine choosing the arm on one dataset and constructing the interval from fresh, independent pulls of that arm. Conditional on which arm was selected, that new sample is no longer the sample that made it win.

### Last check
Change `E` in the bandit example and distinguish two questions: does expected reward rise, and does interval coverage improve? These need not have the same answer. Return to [the contents](#contents) to revisit any calculation.

**Source scope.** This companion uses the supplied Python files, Python notebook cells, tutorial cheat sheets and weight tables, the reviewed weekly code listings, printed practice questions and both pairs of mock exams. Reference listings are kept separately from teaching adaptations. The portable examples do not require a FashionMNIST download or the missing early-stopping CSV. The saved HTML is a Jupyter export of this notebook.''')
N.metadata['title']='Machine Learning · Python laboratory | BUSI50003'
for i,c in enumerate(cells):c.id='ml-thumbnail' if c.source.startswith('tower_demo(') else 'ml-'+str(i).zfill(3)
nb.validate(N);nb.write(N,base/'Machine_Learning_Python.ipynb');(base/'listings.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2));print(len(cells),'cells;',len(ledger),'listings')
