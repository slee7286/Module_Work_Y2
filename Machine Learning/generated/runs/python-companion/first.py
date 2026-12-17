from pathlib import Path
import re,io,hashlib,json,zipfile,base64,html,ast
import nbformat as nb
import black
from annotations import GUIDE
from PIL import Image
import pymupdf
base=Path(__file__).parent.resolve();m=base.parents[2];src=m/'source';T=src/'tutorials';L=src/'lectures';old=base.parent/'complete-20261215'/'earlier'
N=nb.v4.new_notebook(metadata={'kernelspec':{'display_name':'Python 3 (ipykernel)','language':'python','name':'python3'}});cells=N.cells;ledger=[]
def md(s):cells.append(nb.v4.new_markdown_cell(s.strip()))
def py(s):
 s=s.strip();ast.parse(s)
 s=black.format_str(s,mode=black.Mode(line_length=88,is_ipynb=True)).strip()
 cells.append(nb.v4.new_code_cell(s))
def ref(name,s,desc):
 s=s.strip();assert '```' not in s
 md(f'<details>\n<summary>{html.escape(name)}</summary>\n\n{desc}\n\n```python\n{s}\n```\n\n</details>');ledger.append({'listing':name,'cell':len(cells),'sha256':hashlib.sha256(s.encode()).hexdigest()})
def start(i,title,origin):md(f'<a id="w{i}"></a>\n\n## {i:02} · {title}\n\n**{origin}** · [Contents](#contents)')
def notes(key,groups):
 f=old/f'Machine_Learning_{key}.tex';b=[x.strip() for _,x in re.findall(r'\\begin\{(Verbatim|verbatim|lstlisting)\}(?:\[.*?\])?\n(.*?)\\end\{\1\}',f.read_text(),re.S)];seen={};covered=[]
 for ids,desc in groups:
  for i in ids:
   covered.append(i);seen.setdefault(b[i],[[],desc])[0].append(i+1)
 assert sorted(covered)==list(range(len(b))),key
 for j,(x,(nums,desc)) in enumerate(seen.items()):
  if key in GUIDE:desc=GUIDE[key][nums[0]]
  ref(f'{key.replace("_"," ")} · listing '+', '.join(map(str,nums))+' · '+desc.split('.')[0],x,desc)
def source(f,desc):ref(f.name+' · complete file',f.read_text(),desc)
def nbsource(f,explanations):
 n=json.loads(f.read_text());original=[(i,c) for i,c in enumerate(n['cells']) if c['cell_type']=='code' and ''.join(c['source']).strip()];assert len(original)==len(explanations)
 for (i,c),desc in zip(original,explanations):ref(f'{f.name} · cell {i+1} · {desc.split(".")[0]}',''.join(c['source']),desc)
md('''<style>
body.jp-Notebook > main {max-width:1100px; margin:auto; padding-bottom:48px}
body.jp-Notebook .jp-RenderedMarkdown {font-size:16px; line-height:1.64; color:#1a293c}
body.jp-Notebook .jp-RenderedMarkdown h1 {font-size:2.05em; font-weight:650; line-height:1.16; letter-spacing:-.03em}
body.jp-Notebook .jp-RenderedMarkdown h2 {font-size:1.65em; font-weight:650; line-height:1.24; border-top:2px solid #087775; padding-top:18px; margin-top:1.2em}
body.jp-Notebook .jp-RenderedMarkdown h3 {font-size:1.26em; font-weight:600; line-height:1.3}
body.jp-Notebook .jp-RenderedMarkdown a {color:#046964; text-underline-offset:3px}
body.jp-Notebook .jp-RenderedMarkdown a:hover {text-decoration:underline}
body.jp-Notebook .jp-RenderedMarkdown table {width:100%; font-size: .94em; margin:1em 0}
body.jp-Notebook .jp-RenderedMarkdown th {color:#fff; background:#183852; padding:9px}
body.jp-Notebook .jp-RenderedMarkdown td {padding:7px 10px; vertical-align:top}
body.jp-Notebook .jp-RenderedMarkdown td:first-child {width:15%}
body.jp-Notebook [id="cell-id=ml-000"] td:first-child {width:38%}
body.jp-Notebook .jp-RenderedMarkdown details {border-left:3px solid #93c8c2; background:#f1f7f7; padding:6px 12px; font-size:.94em; line-height:1.5}
body.jp-Notebook .jp-RenderedMarkdown details[open] {padding-bottom:12px}
body.jp-Notebook .jp-RenderedMarkdown summary {cursor:pointer; color:#075f5a; font-weight:560}
body.jp-Notebook .jp-RenderedMarkdown summary:hover {color:#102c4a}
body.jp-Notebook .jp-RenderedMarkdown details p {margin:.75em 0}
body.jp-Notebook .jp-RenderedMarkdown details pre {background:#fff; padding:13px; margin:0; overflow:auto; white-space:pre; font-size:14px}
body.jp-Notebook .jp-InputArea-editor {padding:8px; border-radius:5px; background:#f8f9fb; border-color:#dce4ed}
body.jp-Notebook .jp-CodeCell pre {font-size:14px; line-height:1.46}
body.jp-Notebook .jp-OutputArea {margin:7px 0}
body.jp-Notebook .jp-OutputArea img {max-width:100%;height:auto}
body.jp-Notebook [id="cell-id=ml-thumbnail"] .jp-InputArea pre {white-space:pre; overflow:auto; max-height:5.5em}
@media (max-width:700px){ body.jp-Notebook .jp-RenderedMarkdown {font-size:15px} body.jp-Notebook .jp-RenderedMarkdown td{padding:6px} body.jp-Notebook .jp-RenderedMarkdown h1{font-size:1.8em} }
</style>

<a id="contents"></a>

# Machine Learning | Python laboratory

**BUSI50003 · Economics, Finance and Data Science · Autumn 2026**

Before running a cell, predict its output. What shape will the array have? Which observations affect the estimate? What changes if you replace the denominator? Compare your prediction with the saved result, then change one line and try again.

| Topic | Trace this operation |
|:---|:---|
| [01 · Python and NumPy](#w1) | Slices, loops, simulations, normal equations |
| [02 · Loss and explicit rules](#w2) | Asymmetric mistakes and a chatbot |
| [03 · Monte Carlo](#w3) | From uniforms to James–Stein risk |
| [04 · Neighbours](#w4) | Votes, boundaries, cross-validation and dimension |
| [05 · Optimisation](#w5) | Gradients, Newton, SGD and regularisation |
| [06 · Polynomial models](#w6) | Interpolation, early stopping and validation |
| [07 · Inference](#w7) | Coverage, selection and double ML |
| [08 · Neural networks](#w8) | Cache, differentiate, check with finite differences |
| [09 · PyTorch and unsupervised learning](#w9) | Autograd, clustering, PCA and image compression |
| [10 · Bandits](#w10) | Regret and sequential updates |
| [11 · Midterm practice](#w11) | Seed placement and conditional probability |
| [12 · Final mocks A and B](#w12) | Ridge tuning and inference after adaptive sampling |

### Before running

Use a Python 3.12 kernel with `numpy scipy matplotlib pandas scikit-learn torch pillow ipykernel`. Restart and **Run All** in order. No downloads, interactive input, or writes are required by the exercises. The actual PS7 weights are included. Figures and numeric outputs come from executing the notebook. Where a smaller simulation is used, the original settings remain in the reference listing.

**How to read the examples.** The runnable cells are worked teaching versions. Expand a listing to compare the module code. These references preserve mistakes, PDF punctuation, file dependencies and solution variants. Identical displays share a listing. Dates refer to teaching folders, so the problem set number usually trails the week number. The classroom checks and mock interpretations are independent explanations, not an official marking key.

**Short revision route.** Trace the array shapes in [Week 1](#w1), follow one validation fold in [Week 4](#w4), diagnose the interval bug in [Week 7](#w7), then try [both final papers](#w12) before reading the explanations.
''')
py('''import io, base64
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import norm, t as student_t
from scipy.special import expit
from sklearn.model_selection import KFold, train_test_split
from IPython.display import display
from PIL import Image
import torch
from torch import nn

torch.set_num_threads(1)
torch.manual_seed(17)
np.set_printoptions(precision=5, suppress=True)
plt.rcParams.update({'figure.figsize': (8, 3.5), 'axes.spines.top': False,
                     'axes.spines.right': False, 'font.size': 11, 'figure.dpi': 110})
print('NumPy', np.__version__, '· PyTorch', torch.__version__)''')
start(1,'Trace the data before fitting anything','5–8 October · Tutorial 1 · PS0 · NumPy sheet')
md('''### What has actually been programmed?
The average, the search rule and the sort order below are explicit instructions. No model learns them. A guard for empty input prevents division by zero. Binary search needs sorted values: excluding half the array is justified only by their order. A bubble pass pushes the largest remaining element to the right; the original poll mutates its input. Merge sort instead divides the list and merges sorted halves.''')
py('''from collections import Counter
from heapq import merge

def describe(xs):
    if not xs:
        return None
    avg = sum(xs) / len(xs)
    return avg, sum(x > avg for x in xs), max(xs)

def binary(xs, target):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < len(xs) and xs[lo] == target else None

def bubble(xs):
    xs = list(xs)
    for high in range(len(xs)-1, 0, -1):
        for j in range(high):
            if xs[j] > xs[j+1]:
                xs[j], xs[j+1] = xs[j+1], xs[j]
    return xs

def mergesort(xs):
    if len(xs) <= 1:
        return xs
    cut = len(xs)//2
    return list(merge(mergesort(xs[:cut]), mergesort(xs[cut:])))

values = [5, 1, 4, 2, 8]
assert mergesort(values) == bubble(values) == sorted(values)
print('Mean, number above it, max:', describe([4, 7, 2, 9, 1]))
print('Index of 35:', binary([10,22,35,47],35), '· sorted:', bubble(values))
print(Counter(['cat','dog','cat','bird']), Counter('pass fail pass pass fail pass'.split()))''')
md('''### Predict the shape, then the value
`len` measures the first dimension; `size` counts entries. Slices exclude their right endpoint. A basic slice often shares memory, whereas selecting rows by a boolean mask produces a copy. A reduction removes the axis named, unless `keepdims=True`. Subtracting a column mean therefore uses `axis=0`.''')
py('''M = np.arange(12).reshape(3,4)
print(M, '\\nSub-block:', M[:2,1:3], '\\nRows whose first element exceeds 2:', M[M[:,0]>2])
print('Row totals', M.sum(axis=1), '· column means', M.mean(axis=0))
print('Reshape and stack:', np.vstack(np.split(M,3)).shape)
print('Indices from greatest to smallest:', M[:,1].argsort()[::-1])
v = np.array([1,2,3])
print('Vector vs column:', v.shape, v[:,None].shape, '· subtraction:', (v-v[:,None]).shape)
assert np.allclose((M-M.mean(axis=0)).mean(axis=0),0)''')
md('''A vector minus a column yields **all pairwise differences**. That is useful for distances and disastrous if you meant to subtract one prediction per row. In the NumPy sheet `eye(5)` makes a five-by-five identity despite the adjacent comment; `empty` does not initialise numerical values. Use `@` for matrix multiplication, not `*`.

### From values to decisions
The sheet uses `solve` for a system of linear equations, `argmax` for choosing a class, and `where` for decisions made separately for each entry. Distinguish a class index from a score and the maximum of a whole array from its elementwise maximum with zero. The last operation is exactly the ReLU used in Week 8.''')
py('''A=np.array([[2.,4.],[6.,8.]])
rhs=np.array([5.,6.])
answer=np.linalg.solve(A,rhs)
assert np.allclose(A@answer,rhs)
print('Linear system:',answer)
scores=np.array([[.1,.7,.2],[.8,.1,.1]])
print('Class indices:',scores.argmax(axis=1),'· scores:',scores.max(axis=1))
values=np.arange(-2,3)
assert np.array_equal(np.where(values>0,values,0),np.maximum(0,values))
print('ReLU:',np.maximum(0,values),'· clipped:',np.clip(values,-1,1))''')
md('''### Estimate frequencies and inspect covariance
Indicators convert an event into a number whose average estimates a probability. For the normal example the CDF difference measures a fixed interval, not the fraction of the simulated die rolls. Look at the last two panels: which feature becomes more variable when the covariance changes?''')
py('''rng = np.random.default_rng(42)
flips = rng.integers(0,2,1000)
rolls = rng.integers(1,7,5000)
sample = np.array([4,7,6,3,9,5,8])
print('Head fraction', flips.mean(), '· counts of faces 1–6', np.bincount(rolls,minlength=7)[1:])
print('Mean, population variance, sample variance, population SD:',
      sample.mean(),sample.var(),sample.var(ddof=1),sample.std())
print('Normal probability between 3 and 7:', norm.cdf(7,5,2)-norm.cdf(3,5,2))
fig, ax = plt.subplots(1,3,figsize=(10,3))
x = np.arange(10)
ax[0].scatter(x,x+rng.normal(size=10)); ax[0].set(title='Signal plus noise',xlabel='x',ylabel='y')
for a,rho in zip(ax[1:], [0,.9]):
    cov = np.array([[2,rho],[rho,1]])
    cloud = rng.multivariate_normal([0,0],cov,1000)
    a.scatter(*cloud.T,s=4,alpha=.28); a.axis('equal'); a.set_title(f'Covariance {rho}')
    print('Principal variances:',np.linalg.eigvalsh(cov))
plt.tight_layout(); plt.show()''')
md('''The same marginal variances can give very different clouds. The off-diagonal element is a covariance, not itself a correlation here. The tilt reappears in Week 9. The variance divisor is `n` by default; `ddof=1` removes one degree of freedom for estimating the mean.

### Simulate a model and recover its coefficients
Each of the 2,000 rows supplies one response. The five coefficients run from zero to four. `X.T @ X` is a 5 × 5 Gram matrix. Solve the system instead of forming its inverse. Check the normal equations by testing that no column correlates in sample cross-product with the residual.''')
py('''rng = np.random.default_rng(1)
X = rng.normal(size=(2000,5)); truth = np.arange(5.)
y = X @ truth + rng.normal(size=len(X))
b = np.linalg.solve(X.T @ X, X.T @ y)
print('Design, response, fit:', X.shape, y.shape, b)
assert np.allclose(X.T @ (y-X@b), 0, atol=1e-9)
assert np.allclose(b, np.linalg.lstsq(X,y,rcond=None)[0])''')
md('''### Source desk · Python and NumPy
The original sheet moves from creation and type inspection to filtering, joining, sorting and simulation. `where` chooses values elementwise, while `argsort` supplies indices that can reorder aligned labels. A local random generator has its own state: resetting the global seed does not reset that generator.''')
source(next((src/'miscellaneous').glob('*.py')),'NumPy reference. Compare the shapes above with each axis choice. The seed and OLS examples link data generation to estimation.')
notes('Week_1',[(range(2),'Averages and counts. Divide by the number of values, then count strict exceedances.'),(range(2,5),'Searching. Test for equality before discarding half of a sorted interval.'),(range(5,8),'Sorting. An adjacent swap fixes one inversion; a merge combines sorted halves.'),(range(8,10),'Maximum and frequencies. Track a running best or increment one dictionary entry per item.'),(range(10,15),'Sampling. Count successes or bin outcomes, and divide by the number of draws for a frequency.'),(range(15,19),'Moments and probabilities. Check the variance divisor and subtract CDF values for an interval.'),(range(19,34),'Normal equations. Follow the dimensions from design to response to solve; dot products of vectors are scalars.'),([34,35,36,37,38],'Bubble sort. The sorted tail grows with the outer index.'),(range(39,45),'Squared loss. The second version accidentally uses the global data length. Iterate over targets instead.'),(range(45,50),'Covariance. Off-diagonal covariance tilts the sample cloud; eigh is for symmetric matrices.')])
start(2,'What does a mistake cost?','12–15 October · Tutorial 2 · PS1')
md('''### Spam filtering: the denominator is not the decision rule
A false spam flag loses a legitimate message. If it costs five times as much as missing spam, marking a message as spam costs 5(1−p) in expectation and keeping it costs p. The threshold moves from 1/2 to 5/6. A lower error rate can mean a higher business cost.''')
py('''truth = np.array([0,0,1,1,1]); prob = np.array([.1,.75,.6,.7,.92])
for threshold in [.5,5/6]:
    pred = prob > threshold
    cost = np.where(pred, 5*(truth==0), truth==1)
    print('Cutoff',round(threshold,3),'errors',np.mean(pred!=truth),'cost per email',cost.mean())
prices = np.array([200,200,240]); forecasts = np.array([210,180,250])
print('Mean squared error:',np.mean((forecasts-prices)**2))''')
md('''### The chatbot contrast
A state variable remembers that the previous prompt opened a menu. The response changes with context but no parameters are fitted, so it is still explicit programming. Try moving the exit check below the menu branch. Why could the user become trapped?''')
py('''def dialogue(messages):
    menu = False
    for message in messages:
        key = message.strip().casefold()
        if key in {'exit','quit'}:
            yield 'Goodbye'; break
        if menu:
            yield {'1':'Practise scales','2':'Check the rhythm'}.get(key,'Unknown option')
            menu = False
        elif key == 'menu':
            menu = True; yield '1: scales, 2: rhythm'
        else:
            yield 'Hello' if key in {'hi','hey','hello'} else 'Try menu'
print(list(dialogue(['Hi','menu','2','exit'])))''')
notes('Week_2',[([0],'Weighted classification. A false positive and a false negative can have different prices.'),([1],'Interactive baseline. An input loop dispatches exact strings; the study version supplies test messages instead.'),([2],'Stateful extension. Normalisation, approximate matching, greeting time and saved menu state are programmed, not estimated.')])
start(3,'Simulate an estimator, not just one dataset','19–22 October · Tutorial 3 · PS2 Q4')
md('''### Inverse transform and a fair risk comparison
If U is uniform, the event Φ⁻¹(U) ≤ z is exactly U ≤ Φ(z). Compare the transformed sample with a direct normal draw using the same bins. Fifty observations need not make a smooth bell. Next compare both estimators on **the same draw**, so changes in the loss reflect the estimator rather than unrelated noise.''')
py('''rng = np.random.default_rng(3)
u = rng.random(50)
fig,ax=plt.subplots(1,2,figsize=(9,3)); ax[0].hist(u); ax[0].set_title('50 uniforms')
for v,label in [(norm.ppf(u),'Inverse CDF'),(rng.normal(size=50),'Direct')]:
    ax[1].hist(v,bins=np.linspace(-3.5,3.5,10),alpha=.5,label=label)
ax[1].legend(); ax[1].set_title('Two normal samples');plt.tight_layout();plt.show()''')
md('''The positive-part James–Stein estimator multiplies the sample mean by max(0, 1 − (d−2)/(n‖mean‖²)). Its bias towards zero can reduce total squared error. At d=2 the shrinkage vanishes. Instead of a loop over n independent normals, draw their mean directly with SD 1/√n. Each row below is one simulated estimate, not a training observation.''')
py('''def risks(d, mu, n=5, S=10000):
    means = rng.normal(mu,1/np.sqrt(n),size=(S,d))
    squared = np.sum(means**2,axis=1,keepdims=True)
    shrunk = means*np.maximum(0,1-(d-2)/(n*np.maximum(squared,1e-30)))
    costs = np.stack([((b-mu)**2).sum(axis=1) for b in (means,shrunk)])
    return costs.mean(axis=1), costs.std(axis=1,ddof=1)/np.sqrt(S)
fig,axes = plt.subplots(1,2,figsize=(10,3.5)); grid = np.linspace(-3,3,41)
for ax,d in zip(axes,[2,5]):
    out = np.array([risks(d,m) for m in grid])
    for j,label in enumerate(['Mean','Positive-part JS']):
        risk,se = out[:,0,j],out[:,1,j]
        ax.plot(grid,risk,label=label,ls=['-','--'][j]); ax.fill_between(grid,risk-1.96*se,risk+1.96*se,alpha=.15)
    ax.set(xlabel='Common true mean',ylabel='Total squared risk',title=f'd = {d}');ax.legend()
plt.tight_layout();plt.show()''')
md('''**Check the original.** The risk of a mean with independent unit-variance coordinates is d/n. The source bands use the spread of estimates, not of trial losses. The worked bands instead use the standard error of the estimated risk. Also, `np.sum(estimates[:,0]-Mu[m]**2,axis=1)` in the poll would square the target only. Parenthesise the difference before squaring.''')
source(next(T.glob('*_03/*.py')),'Monte Carlo grid. The full file uses 100 grid points, 10,000 samples and explicit observations. Match the estimator axis before summing the coordinate errors.')
notes('Week_3',[([0,1],'Simulation. Compare histogram frequencies with the law of the generating distribution.'),(range(2,8),'Risk curves. Repeated versions and continuation lines use a mean of squared vector lengths, not a squared average error.')])
