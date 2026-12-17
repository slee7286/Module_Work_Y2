"""Own practice implementations, not the supplied source code or an official key.
Run: verification-env/bin/python -I verify_practice.py
All output is confined to this directory. NumPy 2.5.4 used in delivered run.
"""
from pathlib import Path
import itertools
import json
import math
import platform
import random
import time
import numpy as np

HERE = Path(__file__).resolve().parent

def compute_average(xs):
    if not xs:
        return None
    total = 0
    for x in xs:
        total += x
    return total / len(xs)

def count_above_average(xs):
    avg = compute_average(xs)
    if avg is None:
        return 0
    count = 0
    for x in xs:
        if x > avg:
            count += 1
    return count

def linear_search(xs, target):
    for i in range(len(xs)):
        if xs[i] == target:
            return i
    return -1

def binary_search(xs, target):
    lo, hi = 0, len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

def bubble_sort(xs, early=True, bad_bound=False, trace=False):
    # Deliberately in-place: O(1) auxiliary memory; caller copies if needed.
    passes, comparisons = [], 0
    for i in range(len(xs)):
        changed = False
        bound = len(xs)-2 if bad_bound else len(xs)-1-i
        for j in range(bound):
            comparisons += 1
            if xs[j] > xs[j+1]:
                xs[j], xs[j+1] = xs[j+1], xs[j]
                changed = True
        if trace:
            passes.append(xs.copy())
        if early and not changed:
            break
    return xs, passes, comparisons

def merge_sort(xs, descending=False):
    if len(xs) < 2:
        return list(xs)
    mid = len(xs)//2
    left = merge_sort(xs[:mid], descending)
    right = merge_sort(xs[mid:], descending)
    i = j = 0
    out = []
    while i < len(left) and j < len(right):
        take_left = left[i] >= right[j] if descending else left[i] <= right[j]
        if take_left:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]

def my_max(xs, index=False):
    if not xs:
        raise ValueError('maximum of empty input')
    best = 0
    for i in range(1, len(xs)):
        if xs[i] > xs[best]:
            best = i
    return best if index else xs[best]

def divide_max(xs):
    if not xs:
        raise ValueError('maximum of empty input')
    def rec(lo, hi):
        if hi-lo == 1:
            return xs[lo]
        mid = (lo+hi)//2
        a, b = rec(lo, mid), rec(mid, hi)
        return a if a >= b else b
    return rec(0, len(xs))

def count_frequencies(xs):
    counts = {}
    for x in xs:
        counts[x] = counts.get(x, 0) + 1
    return counts

def mse(predictions, targets):
    if len(predictions) != len(targets) or not targets:
        raise ValueError('require equal nonzero lengths')
    total = 0
    for i in range(len(targets)):
        total += (predictions[i]-targets[i])**2
    return total / len(targets)

def ppv(prevalence, sensitivity=.99, specificity=.99):
    return sensitivity*prevalence / (sensitivity*prevalence+(1-specificity)*(1-prevalence))

def main():
    results = {'python': platform.python_version(), 'numpy': np.__version__,
               'provenance': 'Own generated practice implementations; no raw supplied Python executed',
               'seed': 42, 'checks': {}}
    checks = results['checks']
    def check(name, condition):
        assert bool(condition), name
        checks[name] = True
    check('1.1 average and empty', compute_average([4,5,6,7]) == 5.5 and compute_average([]) is None)
    check('1.2 count and empty', count_above_average([4,5,6,7]) == 2 and count_above_average([]) == 0)
    check('1.3 linear found absent empty duplicate', linear_search([10,22,35,47],35)==2 and linear_search([],1)==-1 and linear_search([1,1],1)==0 and linear_search([1],2)==-1)
    check('1.4 binary found absent empty', binary_search([3,5,7,9,11],7)==2 and binary_search([],1)==-1 and binary_search([1,3],2)==-1)
    results['unsorted_binary'] = {str(t): binary_search([9,3,7,1],t) for t in [9,3,7,1]}
    check('1.4 unsorted counterexample misses present 9', results['unsorted_binary']['9']==-1)
    cases = [list(x) for n in range(6) for x in itertools.product([-1,0,1], repeat=n)]
    for xs in cases:
        checkval = sorted(xs)
        assert bubble_sort(xs.copy())[0] == checkval
        assert merge_sort(xs) == checkval
        assert merge_sort(xs, True) == sorted(xs, reverse=True)
        if xs:
            assert my_max(xs)==max(xs)==divide_max(xs)
    check('1.5-1.8 exhaustive small sort and max cases', True)
    results['exhaustive_cases'] = len(cases)
    results['bubble_example'] = bubble_sort([5,1,4,2,8], trace=True)
    results['poll16'] = {'after_j0':[1,4,3,2], 'after_first_pass':bubble_sort([4,1,3,2], trace=True)[1][0]}
    results['bad_bubble_bound'] = bubble_sort([2,1], early=False, bad_bound=True)[0]
    check('poll20 wrong bound counterexample', results['bad_bubble_bound']==[2,1])
    check('1.8 max index first tie', my_max([4,7,2,9,1],True)==3 and my_max([9,9],True)==0)
    try:
        my_max([])
    except ValueError:
        check('1.8 empty raises', True)
    else:
        raise AssertionError('empty maximum')
    freq = count_frequencies(['cat','dog','cat','bird'])
    check('1.9 frequency and empty', freq=={'cat':2,'dog':1,'bird':1} and count_frequencies([])=={})
    results['frequency_ranked'] = sorted(freq, key=freq.get, reverse=True)
    rng = np.random.default_rng(42)
    results['coin'] = {}
    for n in [1000,100]:
        samples = rng.choice([0,1],size=n)
        repeated = rng.binomial(n,.5,size=5000)/n
        results['coin'][n] = {'heads':int(samples.sum()), 'fraction':float(samples.mean()), 'repeat_std':float(repeated.std()), 'theoretical_se':math.sqrt(.25/n)}
    check('2.1 repeated coin stability', results['coin'][1000]['repeat_std'] < results['coin'][100]['repeat_std'])
    results['pass_empirical'] = ['pass','fail','pass','pass','fail','pass'].count('pass')/6
    check('2.2 pass proportion', math.isclose(results['pass_empirical'],2/3))
    results['dice'] = {}
    for n in [100,5000,10000]:
        rolls=rng.integers(1,7,size=n)
        counts=np.bincount(rolls-1,minlength=6)
        results['dice'][n]={'counts':counts.tolist(), 'relative':(counts/n).tolist(), 'expected_count':n/6, 'relative_rmse':float(np.sqrt(np.mean((counts/n-1/6)**2))), 'one_face_se':math.sqrt((1/6)*(5/6)/n)}
        check(f'2.3 dice count sum {n}', counts.sum()==n)
    data=np.array([4,7,6,3,9,5,8])
    results['moments']={'sum':int(data.sum()),'mean':float(data.mean()),'squared_deviations':((data-data.mean())**2).tolist(),'population_variance':float(data.var()),'population_std':float(data.std()),'sample_variance':float(data.var(ddof=1)),'sample_std':float(data.std(ddof=1))}
    check('2.4 manual moments', data.sum()==42 and data.var()==4 and math.isclose(data.var(ddof=1),14/3))
    x=np.arange(10); noise=rng.normal(size=10)
    results['correlation'] = {str(s):float(np.corrcoef(x,x+s*noise)[0,1]) for s in [0,1,5]}
    results['correlation']['independent_example'] = float(np.corrcoef(x,rng.normal(size=10))[0,1])
    results['normal']={'within_one_sd':math.erf(1/math.sqrt(2)), 'above_7':.5*math.erfc(1/math.sqrt(2))}
    check('2.6 normal probabilities', math.isclose(results['normal']['within_one_sd'],.6826894921370859))
    check('2.7 independence', math.isclose(.3*.5,.15))
    results['diagnostic']={'true_positives':100000*.001*.99,'false_positives':100000*.999*.01,'positive_probability':.99*.001+.01*.999,'ppv_rare':ppv(.001),'ppv_common':ppv(.1)}
    check('2.8 PPV exact ratio', math.isclose(ppv(.001),11/122))
    check('poll43 PPV monotonic', all(ppv(p)<ppv(q) for p,q in zip([.001,.01,.1],[.01,.1,.5])))
    joint=np.array([[.1,.2],[.3,.4]])
    indices=rng.choice(4,size=1000,p=joint.ravel())
    empirical=np.bincount(indices,minlength=4)/1000
    results['joint']={'sum':float(joint.sum()),'px1':float(joint[1].sum()),'py1':float(joint[:,1].sum()),'conditional':float(joint[1,1]/joint[:,1].sum()),'independent_candidate':float(joint[1].sum()*joint[:,1].sum()),'sample_frequencies':empirical.tolist()}
    check('2.9 valid dependent joint', math.isclose(joint.sum(),1) and not np.isclose(.4,.7*.6))
    # Independent reimplementation of the shapes and algebra illustrated by the polls.
    n,p=2000,5
    X=rng.normal(size=(n,p)); beta=np.arange(p,dtype=float); e=rng.normal(size=n)
    y=X@beta+e; A=X.T@X; b=X.T@y; bhat=np.linalg.solve(A,b)
    results['shapes']={name:list(v.shape) for name,v in {'X':X,'a':np.ones((n,1)),'beta':beta,'beta_col':beta.reshape(-1,1),'y':y,'bad_broadcast_y':X@beta+e[:,None],'Xt':X.T,'A':A,'b':b,'XXt':X@X.T,'column_y':X@beta[:,None]+e[:,None]}.items()}
    check('poll1-7,10-11,14 shapes', results['shapes']['bad_broadcast_y']==[2000,2000] and results['shapes']['column_y']==[2000,1])
    u=np.arange(1,4);v=np.arange(4,7)
    results['poll8']=[int(np.dot(u,v)),int(np.inner(u,v)),int(u@v)]
    check('poll8 equals 32', results['poll8']==[32,32,32])
    check('poll9 two valid assertions', np.allclose(np.dot(X,beta),np.inner(X,beta)) and (X@beta).shape==(2000,))
    check('poll12-13 inverse comparison', np.allclose(bhat,np.linalg.inv(A)@X.T@y))
    check('poll13 first two impossible inner dimensions', (X@X.T).shape[1]!=X.T.shape[0])
    check('poll13 rectangular matrices not invertible', X.shape[0]!=X.shape[1] and X.T.shape[0]!=X.T.shape[1])
    results['ols']={'betahat':bhat.tolist(),'normal_equation_residual':float(np.linalg.norm(A@bhat-b)),'lstsq_difference':float(np.linalg.norm(np.linalg.lstsq(X,y,rcond=None)[0]-bhat)),'rank_X':int(np.linalg.matrix_rank(X))}
    check('OLS stationarity and independent least squares', results['ols']['normal_equation_residual']<1e-8 and results['ols']['lstsq_difference']<1e-10)
    results['loss']={'equal_lengths':mse([210,180,250],[200,200,240]),'longer_targets_bad_normalisation':(100+400+100)/4}
    check('poll21 empirical MSE', results['loss']['equal_lengths']==200)
    for bad in [([1],[1,2]),([1,2],[1]),([],[])]:
        try:
            mse(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError('loss shape validation')
    check('poll21 safe length validation', True)
    s1=np.array([[2.,0],[0,1.]])
    s2=np.array([[2.,.9],[.9,1.]])
    evals,Q=np.linalg.eigh(s2)
    sample=rng.multivariate_normal([0,0],s2,size=1000)
    results['multivariate']={'sigma1_eigenvalues':np.linalg.eigvalsh(s1).tolist(),'sigma2_eigenvalues':evals.tolist(),'sigma2_eigenvectors_columns':Q.tolist(),'sigma2_determinant':float(np.linalg.det(s2)),'sigma2_correlation':.9/math.sqrt(2),'sample_covariance':np.cov(sample,rowvar=False).tolist(),'shape':list(sample.shape),'eigen_equation_residual':float(np.linalg.norm(s2@Q-Q@np.diag(evals)))}
    check('poll27-33 covariance and eigenvalues', results['multivariate']['shape']==[1000,2] and np.all(evals>0) and np.allclose(evals,[(3-math.sqrt(4.24))/2,(3+math.sqrt(4.24))/2]))
    check('cheatsheet eye5 is not 2x2', np.eye(5).shape==(5,5))
    check('cheatsheet 1d vector not row matrix', np.array([1,2,3]).shape==(3,))
    M=np.arange(12).reshape(3,4)
    check('cheatsheet indexing and axes', M[1,2]==6 and M.sum(axis=0).tolist()==[12,15,18,21] and M.sum(axis=1).tolist()==[6,22,38])
    check('cheatsheet reshape unchanged size', M.reshape(4,3).size==12)
    results['benchmarks_seconds']=[]
    prng=random.Random(42)
    for size in [100,500,1500]:
        vals=[prng.random() for _ in range(size)]
        row={'n':size}
        for label,fn in [('bubble',lambda a:bubble_sort(a)[0]),('merge',merge_sort),('sorted',sorted)]:
            start=time.perf_counter(); out=fn(vals.copy()); row[label]=time.perf_counter()-start
            assert out==sorted(vals)
        results['benchmarks_seconds'].append(row)
    million=[prng.random() for _ in range(1000000)]
    start=time.perf_counter(); out=merge_sort(million); elapsed=time.perf_counter()-start
    check('merge million example sorted', out==sorted(million))
    results['million_merge_seconds']=elapsed
    results['million_bubble_not_run']={'reason':'Avoid roughly 5e11 Python comparisons; comparison bonus exercised on 100, 500, 1500 inputs instead.', 'worst_comparisons':1000000*999999//2}
    results['status']='passed'
    results['check_count']=len(checks)
    (HERE/'verification-results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))

if __name__=='__main__':
    main()
