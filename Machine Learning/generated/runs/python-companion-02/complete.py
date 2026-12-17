"""Build the second edition from the checked first notebook and the complete ML book.
All external listings are inert Markdown. No student or lecturer files are executed.
"""
from pathlib import Path
import ast, base64, collections, html, json, re, subprocess, textwrap
import black
import nbformat as nb
from coverage_check import here, src, stem, master, panels, sha

first = here.parent / 'python-companion' / (stem+'.ipynb')
tex = master/'Machine_Learning_Complete.tex'
assert sha(first.read_bytes())=='f627fea3acf488131911ebfef835346b974040b8975785ea9b98b84b529032d1'
assert sha(tex.read_bytes())=='63b2f41e81a3c74a4ad81efa6a0f92efbf2bd36ca57a5bec8a1dfeab7547292c'
notebook=nb.read(first,4)
old={i:c for i,c in enumerate(notebook.cells,1)}
blocks={i:s for i,(_,s) in enumerate(panels(tex),1)}
added=collections.defaultdict(list)

def new(k,cell):
    cell.id=f'ml-extra-{k}-{len(added[k])}'
    added[k].append(cell)
    return cell

def prose(k,s):return new(k,nb.v4.new_markdown_cell(s.strip()))
def run(k,s):
    text=black.format_str(s.strip(),mode=black.Mode(line_length=88,is_ipynb=True)).strip()
    ast.parse(text)
    return new(k,nb.v4.new_code_cell(text))
def ref(k, title, content, desc, kind='python', quiz=False):
    body=blocks[content] if isinstance(content,int) else content.strip()
    assert '```' not in body and len(desc)>34
    snippet=f'```{kind}\n{body}\n```'
    paragraph=f'{snippet}\n\n{desc}' if quiz else f'{desc}\n\n{snippet}'
    return prose(k,f'<details>\n<summary>{html.escape(title)}</summary>\n\n{paragraph}\n\n</details>')
def replace(k,before,after):
    assert old[k].source.count(before)==1,(k,before[:50])
    old[k].source=old[k].source.replace(before,after)

def attach(k,extra):old[k].source+='\n\n'+extra.strip()

replace(1,'The actual PS7 weights are included.', 'The PS7 weights and the full Queen’s Tower photograph are embedded.')
replace(1,'Figures and numeric outputs come from executing the notebook.', 'The plots and live results come from running the notebook. Separate panels label any output copied from a handout.')
replace(1,'Identical displays share a listing.', 'Some panels are incomplete questions or pseudocode. Use the runnable cells to test them rather than pasting in PDF quotation marks or minus signs. Repeated displays share a listing.')
replace(1,'body.jp-Notebook [id="cell-id=ml-thumbnail"] .jp-InputArea pre {white-space:pre; overflow:auto; max-height:5.5em}', '''body.jp-Notebook [id="cell-id=ml-tower-data"] .jp-InputArea pre {white-space:pre; overflow:auto; max-height:5.5em}
body.jp-Notebook .jp-RenderedMarkdown details summary {overflow-wrap:anywhere}
body.jp-Notebook .jp-RenderedMarkdown details pre {line-height:1.45}
body.jp-Notebook .jp-RenderedMarkdown code {overflow-wrap:anywhere}
body.jp-Notebook .jp-RenderedMarkdown h3 {margin-top:1.4em}''')
attach(1,'''**How to compare versions.** A heading such as “PS5 · supplied” identifies course material. “Independent” means a worked solution or extension. For the optional unmodified scripts, `seaborn` supplies the PS2 palette and `torchvision` supplies FashionMNIST. Neither is required for Run All. You can read the exported HTML without a Python installation.''')
prose(5,'''**Trace the split.** For `[5, 2, 9, 1, 6]`, the left half sorts to `[2, 5]`. The right half merges `[9]` with `[1, 6]`, giving `[1, 6, 9]`. At each comparison only the smaller remaining head can be next. Once one half empties, copy the other tail. In PS0 §1.7, simply reversing the comparison is only correct if *both* recursive halves are already descending. What happens to equal keys? The strict `<` in the supplied merge takes a tie from the right, so it need not preserve the original order of equal records.''')
prose(9,'''### What does NumPy keep when a dimension disappears?
Look at the second coordinate of the first row. A slice can share memory with the original, but selecting a list of indices makes a copy. Check that distinction before transforming a validation fold. A one-dimensional feature has no separate column axis until we add one.''')
run(9,'''probe = np.arange(12).reshape(3, 4)
view = probe[:, 1:2]
selected = probe[:, [1]]
view[0,0] = -1
print('Shape check:', view.shape, probe[:,1].shape, 'values:', probe[0,1], selected[0,0])
assert np.shares_memory(view,probe) and not np.shares_memory(selected,probe)
blocks = np.hsplit(probe,2)
assert np.array_equal(np.hstack(blocks),probe)
print('Cumulative feature totals:',probe.cumsum(axis=0)[-1])
print('Unique values and counts:', np.unique([0,1,1,0,1],return_counts=True))
raw=np.array([0.,np.nan,3.,np.inf]); valid=np.isfinite(raw)
print('Finite mean:',raw[valid].mean(), '· invalid positions:',np.flatnonzero(~valid))''')
prose(9,'''The slice changed the parent to −1, but `selected` still holds 1. The last cumulative total equals the sum over rows. Ignoring non-finite values here is a diagnostic, not a general imputation rule: a missing value is not automatically zero. Two further traps in the supplied cheat sheet: `np.eye(5)` builds a **5 × 5** identity despite its comment, and entries from `empty` have no guaranteed initial value.''')
replace(11,'ax[0].scatter(x, x + rng.normal(size=10))','''noise = rng.normal(size=10)
ax[0].scatter(x, x + noise)
for signal in [x + noise, x + 4*noise, noise]:
    print("Pearson correlation with x:", round(np.corrcoef(x, signal)[0, 1], 3))''')
prose(11,'''`corrcoef` returns a two-by-two matrix: the diagonal compares each variable with itself. Read the off-diagonal entry. Increasing the noise relative to the trend usually weakens the linear relationship. Noise alone has no built-in trend, but a ten-point sample can still have nonzero correlation.

**PS0, pp. 14–16.** If a fair coin gave 54 heads in 100 flips, would 54% look as surprising in 10,000 flips? Estimate the spread across many repetitions. The spread of a fraction scales as the reciprocal of the square root of the number of trials. For the die, subtract one before counting so index zero means face one.''')
run(11,'''def frequency_lab():
    # A local copy of the legacy stream keeps the rest of the notebook unchanged.
    rg = np.random.RandomState(42)
    for n in [100, 1000, 10000]:
        shares=rg.choice([0, 1], size=(500,n)).mean(axis=1)
        print(n,'flips: observed SD',round(shares.std(),4),'· theory',round(.5/np.sqrt(n),4))
    for n in [100,5000,10000]:
        counts=np.bincount(rg.randint(1,7,size=n)-1,minlength=6)
        print(n,'rolls · percentages:',(100*counts/n).round(1))
        assert counts.sum() == n
frequency_lab()''')
ref(11,'PS0 · coin and die · handout commands together', '''np.random.seed(42)
for n in (1000, 100):
    flips = np.random.choice([0, 1], size=n)
    print(np.mean(flips))
rolls = np.random.randint(1, 7, size=5000)
counts = np.bincount(rolls - 1, minlength=6)
plt.bar(np.arange(1, 7), counts)
plt.axhline(len(rolls) / 6, color="black", linestyle=":")
plt.xlabel("Face"); plt.ylabel("Count"); plt.show()''','Independent completion of the handout instructions. The horizontal line is the expected count per face, not a requirement that every bar touch it. A larger sample reduces typical relative error, not necessarily the absolute deviation in counts.')
prose(13,'''### Tutorial 1 · which inverse exists?
With 2,000 observations and five predictors, the design is rectangular. `X.T @ X` can be invertible; `X @ X.T` has rank at most five. Do not allocate the latter just to discover this. On the same example, test which operations preserve a vector of 2,000 predictions.''')
run(13,'''print('Rank of X:', np.linalg.matrix_rank(X), '· Gram shape:', (X.T @ X).shape)
assert np.allclose(np.dot(X,truth),np.inner(X,truth))
assert np.allclose(np.matmul(X,truth),X@truth)
assert np.allclose(np.linalg.pinv(X) @ y,b)
print('Vector:', (X@truth).shape, '· column:', (X@truth[:,None]).shape)
print('Broadcast result:',np.broadcast_shapes((X@truth).shape,(len(y),1)))
G=X.T@X
print('Trace vs sum of eigenvalues:',np.trace(G),np.linalg.eigvalsh(G).sum())''')
ref(13,'Tutorial 1 · p. 3 · which is an intercept column?', '''np.ones(n)
np.ones((n, 1))
np.ones((1, n))
np.ones((p, 1))''','**Independent answer: B.** To concatenate along axis 1 you need n rows and one column. A is flat, C has one row and D has one row per feature. `np.column_stack` can also turn A into a column, but A alone is not two-dimensional.','python',True)
ref(13,'Tutorial 1 · p. 9 · which products agree?', '''np.dot(X, beta)
np.inner(X,beta)
np.matmul(x,beta)
np.matmul(X,beta)''','**Independent check:** with `X.shape == (2000,5)` and `beta.shape == (5,)`, dot, inner and matmul applied to X all contract its five columns. The first and third statements in the poll both hold for these shapes. The lower-case `x` is a different name; a one-dimensional beta is itself valid. Try a column beta instead: matrix multiplication still works but inner now tries to contract axes of length 5 and 1.','python',True)
ref(13,'Tutorial 1 · p. 13 · which proposed replacement works?', '''betahat = np.linalg.inv(X @ X.T) @ X.T @ y
betahat = np.linalg.inv(X @ X.T) @ X.T @ y
betahat = np.linalg.inv(X.T) @ X @ y
betahat = X.T @ np.linalg.inv(X) @ y''','**Independent answer: none as printed.** The first two choices repeat a singular matrix with incompatible subsequent dimensions. The other inverses are of rectangular matrices. For full column rank, the textbook expression is `np.linalg.inv(X.T @ X) @ X.T @ y`; `lstsq` avoids explicitly forming the inverse.',quiz=True)
attach(14,'''**Reading the long sheet.** `arange` excludes the stop, whereas `linspace` normally includes it. `reshape` preserves the entry count; `flatten` copies, and `ravel` may share storage. `maximum` compares element by element, `max` reduces an axis, and `argmax` tells you where the winner was. `log1p` retains precision near zero. An outer product produces a matrix rather than a scalar: look for it again in the [weight gradients](#w8).''')
# PS1's optional listing crosses a page boundary; the original print clips the ends of two lines.
ps1=next((src/'tutorials').glob('*_02/PS1_sol.pdf'))
raw=subprocess.check_output(['pdftotext','-layout','-f','4','-l','5','-W','2200','-H','2000',str(ps1),'-']).decode()
p4,p5=raw.split('\f')[:2]
front=p4.split('Optional Extensions (Combined Example):')[1].strip().rsplit('\n',1)[0].rstrip()
end=p5.split('Note: The chatbot')[0].rstrip().splitlines()
# Poppler puts 1 extra space before the outer elifs, 2 before the inner time check.
def align(line):
    indent=len(line)-len(line.lstrip())
    if not line.strip(): return ''
    assert indent in (9,13,14,17,18), repr(line)
    return ' '*(indent//4*4)+line.lstrip()
chatbot=front+'\n'+'\n'.join(align(l) for l in end)
ast.parse(chatbot)
ref(52,'PS1 · supplied optional chatbot · solution pp. 4–5',chatbot,'''**Trace:** ask “what is my name” before and after “my name is Ana”. `name` persists between turns and `.lower()` also affects the stored spelling. A greeting chooses from a fixed list; the time test reads the clock. The menu consumes an extra input and `break` exits the surrounding loop. Nothing updates a learned parameter. This is the supplied 2025-labelled example, with page indentation restored. It is a reference so Run All never waits for input. The following study extension is different.''')
replace(53,'Stateful extension. Normalisation','Independent study extension. Normalisation')
ref(59,'Tutorial 3 · p. 10 · what exactly is squared?', '''np.sum(estimates[:,0]-Mu[m]**2,axis=1)''','**As printed, none of the offered interpretations is exact.** Exponentiation happens before subtraction. For each of S trials, this adds the d estimated coordinates and subtracts d times the squared true mean. It neither squares the errors nor averages across trials. Compare with listing 7 below.','python',True)
assert old[60].source.split('```python')[1] == old[63].source.split('```python')[1]
del old[60]
replace(63,'Week 3 · listing 3 · Compute paired risks','Week 3 · listing 3 · ps2_p4_sol.py · complete file')
replace(63,'Compute paired risks.','The original uses 100 grid points, 10,000 trials per point and explicit observations.')
replace(64,'Read the printed variant. Track','The printed page clips the ends of plotting commands. Listing 3 above contains the intact plotting loop, including both shaded regions. Treat the typographic quotes here as print, not Python. Track')
ref(72,'Lecture 3 · cross-validation pseudocode · lecture2b.pdf p. 33','''KFoldXV(D, A, loss, k):
    partition D into disjoint folds D[1], ..., D[k] covering every row
    for j = 1, ..., k:
        f[j] = A(D excluding D[j])
        for i in D[j]:
            e[i] = loss(Y[i], f[j](X[i]))
    return e''','Lecture algorithm in plain notation. The return value has one out-of-fold error per observation. Average that vector, not an unweighted mean of unequal fold means. The split indices in the live code refer to positions in the training subset.','text')
ref(135,'Lecture 5 · early stopping pseudocode · p. 14','''Input: initial parameters θ₀, patience p, updates per check n
Output: Best parameters θ* and their step i*
θ, i, j, v, θ*, i* = θ₀, 0, 0, ∞, θ₀, 0
while j < p:
    update θ for n steps; i = i + n
    v_new = validation error at θ
    if v_new < v:
        j, θ*, i*, v = 0, copy(θ), i, v_new
    else:
        j = j + 1
return θ*, i*''','Lecture algorithm in plain notation. The counter `j` tracks consecutive misses. It resets when the validation error falls. In the live code a finite cap also prevents an unlimited run.','text')
for i in (140,141,142):del old[i]
ref(139,'PS5 · supplied stopping loop · solution p. 6',121,'`i` counts updates, `k` counts evaluations, and `j` counts misses since the best evaluation. Copying the best iterate prevents later updates from overwriting it. The printed split line runs beyond the page edge; its ending is recovered from the PDF text layer.')
ref(139,'PS5 · separate training and validation metrics · independent',122,'Pass two loss functions if validation measures a different goal. A step is always taken before scoring. With `skipped=2`, three training losses appear per validation loss. For validation losses 4, 1, 0, 1, 4 and patience two, return the third state, not the fifth.')
ref(139,'PS5 · supplied OLS and Ridge comparison · solution pp. 7–8',123,'The first column is the response. Add an intercept to the other 30 columns. The call overrides the default learning rate and the heuristic counts the entire history. The original needs `ps6p2.csv`, the previous function saved as `PS6_P1_early_stopping.py`, an initial `beta0` such as `np.zeros(X.shape[1])`, and straight quotes in the plot arguments. The off-page title is recovered from the text layer.')
ref(139,'PS5 · printed results, not a rerun · solution p. 8',124,'The first group uses 300 observations and the second uses 31. In the latter, full-rank OLS can fit 31 coefficients to 31 rows almost exactly. These are full-prefix errors, **not test errors**: the stopped fit used fewer training rows than full-sample OLS and Ridge. The live comparison uses the same fitting rows for all three.','text')
prose(149,'''### Why did the supplied notebook pick a different degree?
The preceding experiment uses a modern random generator, rescaled powers and numerical rank. It selects degree 5 by the corrected criterion. Reproduce the solution’s two settings below with its legacy stream, unscaled features, nominal parameter count and fold seed. The number 42 is not enough to specify a random sample unless the generator and the order of draws also agree.''')
run(149,'''from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression

def ps5_choices():
    data_rng=np.random.RandomState(42)
    values=data_rng.uniform(0,2*np.pi,30)
    y5=np.sin(values)+data_rng.normal(0,np.sqrt(.2),30)
    splits=list(KFold(3,shuffle=True,random_state=42).split(values))
    scores=[]
    for d in range(len(y5)):
        # Only fixed powers are constructed here. Fitted transformations belong inside each fold.
        P=PolynomialFeatures(d,include_bias=True).fit_transform(values[:,None])
        fitted=LinearRegression().fit(P,y5).predict(P)
        corrected=np.mean((fitted-y5)**2)+2*.2*P.shape[1]/len(y5)
        errors=[]
        for fit,test in splits:
            prediction=LinearRegression().fit(P[fit],y5[fit]).predict(P[test])
            errors.append(np.mean((prediction-y5[test])**2))
        scores.append((corrected,np.mean(errors)))
    return pd.DataFrame(scores,columns=['Corrected','Three-fold CV']).rename_axis('Degree')
original_grid=ps5_choices()
print('PS5 original settings:',original_grid.idxmin().to_dict())
display(original_grid.iloc[:6].round(4))
assert original_grid.idxmin().tolist()==[3,3]''')
prose(149,'''Both columns now favour the cubic, matching the saved solution. The corrected losses for degrees 3 and 4 are close. Neither procedure proves that the underlying sine function is a cubic. The output panels below are copied from the source, not generated by this rerun.''')
ref(155,'PS5 · supplied output · cell 13',131,'The printed choice minimises training MSE plus the optimism adjustment. Raising the degree must improve fit enough to pay for another parameter.','text')
ref(156,'PS5 · supplied output · cell 15',133,'The number is the degree with the smallest average held-out loss. These particular folds give the same answer as the correction.','text')
replace(157,'Mini-batch SGD. The learning rate decays per step, not per epoch; compare with the Week 5 experiment.', 'The learning rate decays per step, not per epoch. Every batch divides by its actual length. The recorded error is a sum of squares, not the Week 5 mean, and the stopping test measures coefficient distance from the OLS fit. Smaller batches take more steps per epoch and therefore also shrink the rate faster.')
del old[160]
ref(159,'PS6 · Q2 · Tutorial 7 · exam-style listing',138,'Read the design once, then trace one iteration. Which parameter is accepted but unused? Line 18 must compare the interval with the true vector, not with the estimates. The blank lines preserve the question’s numbering.')
for index,topic,why in [
(152,'What shape is y?', 'This is shape notation, not Python. The abbreviated pair multiplies to a vector of length n. The complete listing adds an intercept so its actual design is n × p and its coefficient vector has length p. Adding length-n noise still gives length n.'),
(154,'Read the inverse Gram matrix', 'Here `^T` denotes a transpose in mathematics, not a Python exponent. `Gi` has shape p × p when the columns are independent. Multiplying it by `X.T @ y` gives coefficients, not the n fitted responses.'),
(158,'Where are the interval endpoints?', 'For each coefficient, subtract and add 1.96 standard errors. The interval is centred on the estimate and its full width is 3.92 standard errors. This choice approximates a two-sided 95% normal interval, regardless of the alpha supplied.'),
(160,'What does cv count?', 'The comparisons produce a Boolean for each coefficient. Adding those indicators counts successes separately. Dividing by S estimates marginal coverage, not the probability of every interval covering simultaneously.'),
(161,'What does the simulation return?', 'The ellipsis hides the repeated response draws. A length-p array comes back, one coverage estimate per coefficient. Averaging this vector again would conceal which interval had failed.'),
(163,'Where is alpha used?', 'It is absent from the endpoint calculations. Replacing 0.05 by 0.01 in the call changes neither the hard-coded critical value nor the nominal width at a fixed design.')]:
    ref(161,'Tutorial 7 · '+topic,index,why,'text',True)
ref(161,'PS6 · supplied quantile fix · Q2',139,'Split the error probability equally between the two tails. Replace the illustrative assignment with the function argument and use the resulting quantile at both endpoints. The next cell checks that increasing confidence cannot remove a previously covered draw.')
ref(167,'PS6 · nonlinear generator · independent extension',140,'The first two optional coefficients bend the treatment equation; the other two add direct nonlinear effects to the response. Set all four to zero for the linear experiment. With `beta1=2`, the target slope remains 2, even when the raw regression confounds it with the omitted terms.')
ps6=json.loads(next((src/'tutorials').glob('*_07/*.ipynb')).read_text())['cells'][5]
printed='\n'.join(''.join(o.get('text',o.get('data',{}).get('text/plain',[]))).rstrip() for o in ps6['outputs'])
ref(171,'PS6 · supplied simulation tables · cell 6',printed,'These are the saved results from 1,000 repetitions per sample size. At n = 1,000 the pretest interval covers in 29.9% of trials versus 95.4% for the full model. The shorter pretest interval is not a free precision gain. As the sample grows the omitted effect also changes; this is not a comparison at fixed confounding strength.','text')
for j,s in [(165,'Read `n2` as `n−2`. The recursive calls recompute the same smaller arguments. At n = 3 the two branches ask for F(2) and F(1).'),(166,'Read `i1` and `i2` as `i−1` and `i−2`. The displayed vector uses one-based storage, so position n+1 stores F(n). The live implementation keeps only the last pair.')]:
    ref(175,f'PS7 · printed pseudocode {j-164} · p. 2',j,s,'text')
ref(178,'PS7 · plot the two activation functions · independent',170,'Use the `activation` helper in the PS7 Q2 file below. Both functions keep the vector shape. The sigmoid approaches one, whereas ReLU is linear on the positive side. The live plot adds tanh for comparison.')
prose(180,'''### Tutorial 8 · complete the missing lines
Choose an option before reading the explanation beneath each snippet. Use the layer indexing of the supplied PS7 function: `a[0]` is the input and `a[l]` feeds weight matrix `l`. These are independent worked answers, not poll scores.''')
questions=[
('Increasing sigmoid','A. A positive input makes the negative exponent smaller, so the result rises towards one. B decreases, C is the derivative and D is ReLU.'),
('Elementwise ReLU','B. The input −2, 0, 3 should give 0, 0, 3. A keeps the negative side, C is a derivative mask and D collapses the vector.'),
('Affine map','A. Rows index outputs, so multiply by the incoming vector before adding the output bias. B transposes the map, C puts the bias in input space and D never takes the dot products.'),
('Which activation?','C. Apply this layer’s activation to the new pre-activation. At layer zero, `l-1` would silently choose the last function. A derivative is not the forward map.'),
('Allocate a gradient','A. Each weight needs one derivative, with the same shape and floating type. B allocates a vector, C fills with ones and D uses another layer’s dimensions.'),
('Two-sided slope','B. Subtract the loss at the lower endpoint from the loss at the upper one. The perturbations are two step lengths apart, so dividing by h alone doubles the estimate.'),
('Undo the perturbation','A. Every new derivative must be measured at the same parameter vector. A perturbed entry left behind changes the evaluation point for subsequent entries.'),
('ReLU slope at zero','C. The stated convention is zero at the kink. The strict positive test implements that convention. Ordinary two-sided differentiability at zero is not implied.'),
('Half-squared loss','A. Differentiating the square contributes a factor of two, cancelling the half. Reversing the residual would reverse the gradient.'),
('One reverse step','D. The outer product puts output units on rows and incoming activations on columns. The bias derivative is delta. Apply the final line only if `l > 0`; the transpose carries sensitivities back before the preceding activation derivative is applied.')]
for j,(label,why) in enumerate(questions):
    ref(180,f'Tutorial 8 · p. {j+10} · {label}',183+j,'**Independent answer:** '+why,'text',True)
ref(185,'PS7 · a single scalar entry · independent compatibility fix',180,'The loss in the supplied implementation can be a one-element vector. Extract its scalar before assigning to one matrix entry. This fixes an array-shape issue; it does not change the difference quotient.')
ref(185,'Lectures 7–8 · backward pass with biases · lecture7.pdf p. 54','''h[0] = x
for l = 1, ..., L+1:
    z[l] = W[l] @ h[l-1] + b[l]
    h[l] = g[l](z[l])
incoming = derivative of loss with respect to h[L+1]
for l = L+1, ..., 1:
    delta = incoming * derivative(g[l], z[l])
    dW[l] = outer(delta, h[l-1]); db[l] = delta
    incoming = W[l].T @ delta
# For softmax output with cross-entropy, start with output delta = prediction - one_hot_target.''','Lecture pseudocode in plain notation. The maths is one-based, whereas the Python weight list begins at zero. Keep both the activation and its input: a backward step needs the preceding activation and the local slope. Do not apply the softmax derivative twice.','text')
ref(190,'PS8 · independent solution from the notes · archive to autograd',206,'Set `archive` to your local PS7 ZIP if using this alternative. A table has one extra column for the bias. Linear layers occupy the even positions in `Sequential`. Only the copy is outside gradient recording. The live cell instead reads the same five tables from memory.')
ref(190,'PS8 · independent solution from the notes · compare all 25 entries',207,'This continues the preceding listing. Store local slopes, multiply sensitivities backwards, then compare autograd with an outer product and central differences. `finally` restores the perturbed value even when an evaluation fails. The finite-difference tolerance is looser because near-equal losses are subtracted.')
prose(190,'''### Why does PyTorch add the gradients?
For the scalar loss (w−5)² at w = 2, the derivative is −6. Make a new graph at the same weight twice. Predict the second value before running: has the weight moved, or just the gradient buffer?''')
run(190,'''w_probe=torch.tensor(2.,requires_grad=True)
for pass_number in (1,2):
    ((w_probe-5)**2).backward()
    print('Pass',pass_number,'· weight',w_probe.item(),'· accumulated gradient',w_probe.grad.item())
assert w_probe.grad.item()==-12
w_probe.grad.zero_()
print('After clearing:',w_probe.grad.item())''')
prose(190,'''The weight stayed at 2. `backward()` computed derivatives, but no optimiser made a step. In the next exercise, clearing after every micro-batch would erase the contributions that we are trying to combine.''')
ref(193,'Lectures 7–8 · train a network · lecture7.pdf p. 60','''Initialise random weights and zero biases.
Shuffle the training rows and form batches of size B.
for each epoch:
    for each batch:
        run the forward and backward passes for its observations
        for each layer, subtract learning_rate × mean batch gradient from weights and biases
    evaluate validation loss; retain parameters with the lowest validation loss''','Lecture algorithm in plain notation. The loss reduction gives the mean gradient by default. A final short batch has its own size. The optional script reports performance on a test set; do not select the epoch on those test results. Use a validation split for that choice.','text')
ref(198,'PyTorch · supplied requirements.txt · cheatsheet.zip',193,'These are the installation notes from the archive, not commands to run in a cell. The comments record a tested environment, not exact version pins. The independent Run All examples use the packages listed at the top of the notebook.','text')
prose(199,'''**How to adapt the sheet.** A dataset supplies an individual image and label; a loader assembles batches. The on-demand transform scales image intensities, whereas `TensorDataset` expects prepared tensors. Both data and parameters must be on the same device. Momentum carries a moving direction across steps; Adam rescales using past first and second moments. Dropout randomises the training pass, so use evaluation mode for a stable prediction. The example accuracies in the source comments are not results from this notebook.''')
old[209].source='''### Queen’s Tower: how much can we discard?
The full original `queen_bw.png` is embedded in the next data cell. Run it once; it needs no file path. Like `image.py`, read the colour channels as luminance, treat rows as observations and centre each column. Compare the original against all six ranks with a common grey scale. Measure error **before** clipping for display. The theoretical storage count includes the column means, left vectors, singular values and right vectors, not compressed PNG bytes.'''
png=next((src/'lectures').glob('*_09/queen_bw.png')).read_bytes()
data=new(209,nb.v4.new_code_cell('# Embedded source: queen_bw.png. The next cell handles decoding and PCA.\ntower_bytes = base64.b64decode("""\n'+base64.encodebytes(png).decode()+'""")'))
data.id='ml-tower-data';data.metadata['jupyter']={'source_hidden':True}
old[210].source='''def tower_demo(raw):
    rgb = np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"), dtype=float) / 255
    tower = rgb @ np.array([0.299, 0.587, 0.114])
    h, w = tower.shape
    print("Full image:", h, "rows by", w, "columns")
    fac = pca_svd(tower)
    assert np.allclose(rebuild(fac, min(h, w)), tower)
    fig, axes = plt.subplots(2, 4, figsize=(11, 7.1), layout="constrained")
    ranks = [1, 5, 20, 50, 100, 200]
    errors = []
    for ax, rank in zip(axes.flat, [None] + ranks):
        pic = tower if rank is None else rebuild(fac, rank)
        ax.imshow(pic.clip(0, 1), cmap="gray", vmin=0, vmax=1)
        ax.axis("off")
        ax.set_title("Original" if rank is None else f"Rank {rank}")
        if rank:
            fraction = (w + rank * (1 + h + w)) / (h * w)
            errors.append(np.mean((tower - pic) ** 2))
            print(f"Rank {rank:3}: {fraction:.2%} of scalars · MSE {errors[-1]:.7f}")
    assert np.all(np.diff(errors) <= 1e-12)
    axes[-1, -1].loglog(ranks, errors, marker="o", color="#046964")
    axes[-1, -1].set(xlabel="Rank", ylabel="Pixel MSE", title="Error vs rank")
    plt.show()'''
old[211].source='''**Predict first.** For the study-guide calculation with 600 × 400 pixels and rank 20, compare 400 + 20(600+400+1) stored numbers with 240,000 pixels. How will that fraction change for the actual photograph? If you store `scores = U * s` rather than U and s separately, subtract one scalar per component from that count.'''
old[212].source='''print("Study-guide scalar fraction:", (400 + 20 * (600 + 400 + 1)) / 240000)
tower_demo(tower_bytes)''';old[212].id='ml-tower-demo';old[212].metadata={}
prose(217,'''### Tutorial 9 · when is a fit finished?
This is the closing optimisation exercise from the notes. Suppose we knew the exact sample minimiser. Would being within 0.01 of it guarantee the same accuracy relative to the true coefficient? Use the same simulated response for Newton, gradient descent and the direct fit. The mean squared error here is **not halved**, so the gradient and Hessian each carry a factor two.''')
ref(217,'Tutorial 9 · independent worked listing · least squares and Newton',208,'The random design has four columns. Full-rank least squares solves the sample problem, not the population one. For a quadratic the Hessian is constant, so one full Newton step from zero reaches the sample solution.')
ref(217,'Tutorial 9 · independent continuation · stop by distance',209,'The inverse of the largest Hessian eigenvalue gives a stable step. The initial loss belongs at index zero. Recording i updates therefore needs i+1 entries, and the unused buffer must be dropped before plotting.')
run(217,'''def compare_stops():
    gen=np.random.default_rng(0)
    features=gen.random((100,4)); truth=np.arange(1.,5.)
    response=features@truth+gen.normal(size=len(features))
    target=np.linalg.lstsq(features,response,rcond=None)[0]
    hessian=2*features.T@features/len(response)
    def gradient(b):return 2*features.T@(features@b-response)/len(response)
    b=np.zeros(4)
    newton=b-np.linalg.solve(hessian,gradient(b))
    np.testing.assert_allclose(newton,target,atol=1e-12)
    step=1/np.linalg.eigvalsh(hessian)[-1]
    history=[np.mean((features@b-response)**2)]
    while np.linalg.norm(b-target)>.01 and len(history)<=10000:
        b -= step*gradient(b)
        history.append(np.mean((features@b-response)**2))
    print(len(history)-1,'updates · MSE:',round(history[0],5),'to',round(history[-1],5))
    print('Distance to OLS:',np.linalg.norm(b-target),'· distance to truth:',np.linalg.norm(b-truth))
    assert np.linalg.norm(b-target)<=.01 and np.all(np.diff(history)<=1e-12)
compare_stops()''')
prose(217,'''The optimisation error is small, but the statistical error remains: even the exact OLS solution fitted one noisy sample. In a real optimisation problem the minimiser is usually unknown, so monitor the gradient or the change in the objective. For predictive performance use separate validation data.''')
replace(240,'return a,b,i','return a,b, i');replace(240,'a_star, b_star, i_star = o(X,y)','a_star, b_star, i_star = o(X, y)')
replace(245,'This transcription preserves the supplied algorithm and converts print typography to Python.', 'The expandable panel preserves the printed quotation marks. The executable cell converts them to straight Python quotes.')
del old[246]
ref(245,'Final B · 35-line exam listing · printed form',213,'Follow the arguments passed into `fun1` and `fun2` on lines 27–28. Identify the true mean used on lines 29–30. The two printed strings use typographic quotes, so use the live cell below for execution.')
ref(247,'Final B · output printed on the paper',214,'Compare these supplied results with the two newly computed outputs above. The first setting has widely separated means. The second selects from many equally good arms. Which one should make selection bias most visible?','text')
replace(248,'The saved HTML is a Jupyter export of this notebook.', 'The HTML is a native Jupyter export of this executed notebook. To make your own export after editing, save the notebook with its outputs and use JupyterLab’s HTML export or `jupyter nbconvert --to html --template lab Machine_Learning_Python.ipynb`.')
from inline_examples import enrich
enrich(prose,run,ref,replace,attach)
notebook.cells=[]
for k in range(1,249):
    if k in old:notebook.cells.append(old[k])
    notebook.cells.extend(added[k])
ledger=[]
for i,c in enumerate(notebook.cells,1):
    if c.cell_type=='code':
        ast.parse(c.source);c.outputs=[];c.execution_count=None;c.metadata.pop('execution',None)
    elif c.source.startswith('<details>'):
        title_match=re.search(r'<summary>(.*?)</summary>',c.source)
        code_match=re.search(r'```[^\n]*\n(.*?)\n```',c.source,re.S)
        assert title_match and code_match, c.id
        name=html.unescape(title_match.group(1))
        body=code_match.group(1).strip()
        ledger.append(dict(listing=name,cell=i,sha256=sha(body.encode())))
nb.validate(notebook)
nb.write(notebook,here/(stem+'.ipynb'))
(here/'listings.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
print(len(notebook.cells),'cells,',len(ledger),'expandable listings')
