"""Worked versions of prompts and inline examples that are not standalone listings."""


def neighbours(prose, run):
    prose(77, '''### PS3 Q3–6 · how much does the choice of k depend on the sample?
**Independent solution at the sheet’s settings.** The small example above uses binary labels. For more than two classes, average votes no longer make sense: the average of labels 0 and 2 is 1 even if nobody voted for it. Count votes instead. Here two equally popular classes are separated by the order in which their nearest members occur.''')
    run(77, '''def knn_classify(X_train, Y_train, x_test, k):
    if not 1 <= k <= len(X_train) or len(Y_train) != len(X_train):
        raise ValueError('Check k and the number of labels')
    distances = np.linalg.norm(np.asarray(X_train)-x_test, axis=1)
    order = np.argsort(distances, kind='stable')[:k]
    return Counter(np.asarray(Y_train)[order]).most_common(1)[0][0]

print('Tie between 0 and 2:',knn_classify([[0,0],[1,1],[4,4]],[0,2,1],[.9,.9],2))
assert knn_classify(X0,y0,[2,2],3) == vote(X0,y0,[2,2],3)[0]''')
    prose(77, '''**The marketing example.** Use 100 customers, five folds and all the odd values of k from 1 to 15. Keep the features and uniform draws fixed while varying α. A uniform draw below a probability p occurs with probability p, so this produces the same Bernoulli law as `rng.binomial(1, p)`. Changing α shifts the curve as well as changing the response probability above it.

For each fold, find the first 15 neighbours once. The cumulative sum at column `k-1` is the number of positive votes among the first k. Only the held-out rows contribute to the error. Repeat with a second split: does the minimum move?''')
    run(77, '''from sklearn.neighbors import NearestNeighbors

def customer_labels(features, uniforms, alpha):
    below = features[:,1] < boundary(features[:,0]) - alpha
    return (uniforms < np.maximum(below.astype(float),alpha)).astype(int)

def vote_fractions(fit, labels, queries, sizes):
    indices = NearestNeighbors(n_neighbors=max(sizes)).fit(fit).kneighbors(queries, return_distance=False)
    positive = labels[indices].cumsum(axis=1)
    return positive[:,sizes-1] / sizes

def customer_cv(features, labels, sizes, seed):
    error = np.empty((len(labels),len(sizes)),dtype=bool)
    for train_idx, held in KFold(5,shuffle=True,random_state=seed).split(features):
        shares = vote_fractions(features[train_idx],labels[train_idx],features[held],sizes)
        error[held] = (shares > .5) != labels[held,None]
    return error.mean(axis=0)

draw = np.random.default_rng(4)
customers, uniforms = draw.random((100,2)),draw.random(100)
sizes = np.arange(1,16,2)
responses = {a:customer_labels(customers,uniforms,a) for a in (0,.1,.2,.3,.4)}
cv_grid = pd.DataFrame({a:customer_cv(customers,lab,sizes,0) for a,lab in responses.items()},index=sizes)
cv_grid.index.name = 'k'
cv_grid.columns.name = 'α'
second_split = customer_cv(customers,responses[.2],sizes,1)
selected = int(cv_grid[.2].idxmin())
print('First minimiser by α:', cv_grid.idxmin().to_dict())
print('At α = 0.2, second fold split:',sizes[second_split.argmin()])
display(cv_grid)''')
    prose(77, '''**From two dimensions to thirty.** Use the sheet’s radius 0.3, not the earlier variant’s 0.1. A point is in the central cube exactly when every coordinate lies between 0.2 and 0.8. Each new independent coordinate retains 60% of the previous points on average. A Boolean mask lets us simulate all dimensions without allocating a three-dimensional array. Each row is an independent experiment; neighbouring dimensions share draws.''')
    run(77, '''def neighbour_counts(n=10000,p=30,S=100,radius=.3):
    gen=np.random.default_rng(34)
    keep=np.ones((S,n),dtype=bool)
    counts=[]
    for _ in range(p):
        keep &= np.abs(gen.random(keep.shape)-.5) <= radius
        counts.append(keep.sum(axis=1).mean())
    return np.array(counts)

dimensions = np.arange(1,31)
observed = neighbour_counts()
expected = 10000 * .6**dimensions
assert np.all(np.diff(observed) <= 0)
print('Mean and expected count at p=30:',observed[-1],expected[-1])
axis = np.linspace(0,1,200)
gx, gy = np.meshgrid(axis,axis)
maps = vote_fractions(customers,responses[.2],np.c_[gx.ravel(),gy.ravel()],sizes)
fig, panels = plt.subplots(2,3,figsize=(11.5,7),layout='constrained')
for ax,k,caption in zip(panels[0],[1,5,selected],['Local','Smoothed','CV choice']):
    values = maps[:,list(sizes).index(k)].reshape(gx.shape)
    ax.contourf(gx,gy,values,levels=[-.01,.5,1.01],alpha=.24,cmap='coolwarm')
    ax.scatter(*customers.T,c=responses[.2],cmap='coolwarm',s=15,edgecolor='k',linewidth=.35)
    ax.plot(axis,boundary(axis)-.2,'k--',lw=1)
    ax.set(title=f'{caption} · k = {k}', xlabel='Feature 1',ylabel='Feature 2',ylim=(0,1))
left, middle, right = panels[1]
for a in cv_grid:
    left.plot(sizes,cv_grid[a],'.-',label=f'{a:g}')
left.set(title='Noise level α',ylabel='Validation error',xlabel='Neighbours k',xticks=sizes)
left.set_ylim(0,.60)
left.legend(fontsize=8,ncol=3,loc='upper center',frameon=False)
middle.plot(sizes,cv_grid[.2],'o-',label='Split 1')
middle.plot(sizes,second_split,'s--',label='Split 2')
middle.set(title='Same sample, α = 0.2',ylabel='Validation error',xlabel='Neighbours k',xticks=sizes)
middle.legend(fontsize=8)
right.semilogy(dimensions,expected,label='Expected')
positive = observed > 0
right.scatter(dimensions[positive],observed[positive],s=14,color='darkorange',label='Simulated > 0')
right.set(title='A fixed radius of 0.3',xlabel='Dimensions',ylabel='Mean count (log scale)')
right.legend(fontsize=8)
plt.show()''').id='ml-ps3-grid'
    prose(77, '''The top row shows predicted regions, not a test score: the 200 × 200 grid has no observed outcomes. Red points are respondents and blue points are non-respondents. The dashed line marks the change in response probability. Notice how increasing k removes small red islands but smooths the bends too.

**How stable is the choice?** At α = 0.2, k = 3, 7 and 11 all give 20% validation error on the first split. `idxmin` picks the first, not a uniquely optimal model. The second split selects 5 on exactly the same customers. In the last panel the simulated count falls to zero, so its markers disappear on the log scale. The theoretical mean is still positive: about 0.0022 neighbours in 30 dimensions, even with 10,000 observations.''')


def optimisation(prose, run, ref, replace):
    prose(116, '''**PS4 Q1–2 · independent check.** Start on either side of the scalar minimum. The derivative changes sign, so the updates approach 2 from opposite directions. Then use the solution sheet’s scale, the residual sum of squares divided by p, on 50 observations with five regressors. The factor 2/p appears in both derivatives. It changes the effective gradient step, but cancels in the Newton equation.''')
    run(116, '''def scalar_steps(start,rate,steps):
    path=[float(start)]
    for _ in range(steps):
        path.append(path[-1]-rate*(path[-1]-2))
    return path

for start in (3,1):
    print('First two updates:',np.round(scalar_steps(start,.1,2),3))
    final_x=scalar_steps(start,.01,10000)[-1]
    print('After 10,000 updates · x, objective:',final_x, .5*(final_x-2)**2+3)
    assert np.isclose(final_x,2)

def compare_ps4(n=50,p=5):
    gen=np.random.default_rng(0)
    features=gen.random((n,p))
    response=features@np.arange(1,p+1)+gen.normal(size=n)
    solution=np.linalg.lstsq(features,response,rcond=None)[0]
    def loss(b): return np.sum((features@b-response)**2)/p
    def gradient(b): return 2*features.T@(features@b-response)/p
    hessian=2*features.T@features/p
    start=np.zeros(p)
    newton=start-np.linalg.solve(hessian,gradient(start))
    assert np.allclose(newton,solution)
    b=start.copy()
    path=[loss(b)]
    while np.linalg.norm(b-solution)>.01 and len(path)<=10000:
        b-=.01*gradient(b)
        path.append(loss(b))
    assert np.linalg.norm(b-solution)<=.01
    print('Steps to tolerance · gradient:',len(path)-1,'· Newton: 1')
    return path,[loss(start),loss(newton)],loss(solution)

gd_path,newton_path,minimum=compare_ps4()
fig,(left,right)=plt.subplots(1,2,figsize=(9.8,3.4),layout='constrained')
axis=np.linspace(0,4,101)
left.plot(axis,.5*(axis-2)**2+3,label='Objective')
left.plot(axis,axis-2,label='Derivative')
left.axhline(0,color='grey',lw=.7)
left.set(xlabel='x',title='The slope vanishes at x = 2')
left.legend()
right.semilogy(gd_path,label='Gradient descent')
right.semilogy(newton_path,'o-',label='Newton')
right.axhline(minimum,color='k',ls=':',label='OLS minimum')
right.set(xlabel='Updates',ylabel='SSE / p (log scale)',title='Same fit, different routes')
right.legend()
plt.show()''').id='ml-ps4-compare'
    prose(116, '''The tiny difference between the scalar answer and 2 is floating-point rounding. The regression plot shows the objective, not the distance to the fitted coefficient vector. The curve looks flat long before gradient descent passes the coefficient test at update 668. Newton needs just one update because the curvature is constant and the sample design has full column rank. The timing code in the Week 5 listings measures another cost: solving a system per step is more work than evaluating a gradient.

**Now vary the batch size.** The next experiment returns to half the mean squared error, doubles the number of rows and decreases the learning rate once per epoch. Each curve shows the full training MSE after a complete pass.''')
    replace(133,'Trim the history. The initial point', 'When no initial coefficient is given, the function starts at zero. It moves against the gradient until the distance condition fails or the iteration limit is reached. Check which happened before declaring convergence. The initial point')
    ref(143,'Tutorial 6 · p. 7 · which statement about X is valid?', '''(1) X.shape() == (n,1)
(2) X.reshape(-1,1) == (1,n)
(3) X.shape() == (n,)
(4) shape is not callable.''', '''**Independent answer: 4.** Options 1 and 3 try to call a tuple. Option 2 compares array values with a tuple, not shapes. Check `X.reshape(-1, 1).shape == (n, 1)`. To obtain a row, use `X.reshape(1, -1)` instead.''','text',True)
    ref(144,'Tutorial 6 · p. 8 · candidate replacements for least squares', '''(1) np.linalg.inv(X.T@X)@X.T@Y
(2) np.linalg.solve(X.T@X, X.T@Y)
(3) np.min(np.norm(Y - X@β))
(3) np.linalg.inv(X@X.T)@X.T@Y''', '''**Independent answer: none as printed for the raw vector.** The slide repeats label 3. The first two become normal-equation methods if X is replaced throughout by the full-column-rank polynomial design. Solving avoids an explicit inverse, but forming the Gram matrix still squares the condition number. The first 3 uses the wrong norm name and does not optimise over β. The last 3 forms the wrong product: with more rows than columns the row Gram matrix is singular, and the dimensions do not generally conform.''','text',True)
    prose(144, '''**Build the missing helper.** Each row corresponds to one input. For degree two its three entries are 1, x and x². What coefficients should the following exact observations recover? Compare the design-based solution with the full-rank normal equations on this small example only.''')
    run(144, '''def polynomial_regression_matrix(X,d):
    return np.vander(np.asarray(X).reshape(-1),N=d+1,increasing=True)

points=np.array([-2.,-1.,0.,1.,2.])
targets=1+2*points-3*points**2
design=polynomial_regression_matrix(points,2)
coefficients=np.linalg.lstsq(design,targets,rcond=None)[0]
print('Vector, column, design:',points.shape,points.reshape(-1,1).shape,design.shape)
print('Coefficients in ascending power order:',coefficients)
assert np.allclose(coefficients,[1,2,-3])
assert np.allclose(coefficients,np.linalg.solve(design.T@design,design.T@targets))''')
    replace(156,'K-fold error. Refit each transformation and model inside training folds.', 'The powers here are fixed functions of each row and can be constructed before splitting. Fit the regression separately in every fold. Any transformation that learns from the data, such as standardising using sample means, must also be fitted inside each training fold.')
    prose(157, '''### PS5 Q3 · does every batch size reach the target?
**Independent check of the supplied schedule.** Recreate the seeded data and reshuffle each epoch. Use `lstsq` to obtain the OLS benchmark. The step counter persists across epochs but starts afresh for each batch size. Predict which batch receives the smallest learning rate at the end of the first epoch.''')
    run(157, '''def ps5_batch_check():
    gen=np.random.RandomState(42)
    features=gen.uniform(0,1,(100,10))
    response=features@np.arange(1,11)+gen.normal(size=100)
    target=np.linalg.lstsq(features,response,rcond=None)[0]
    rows=[]
    for batch in [1,2,5,10,100]:
        b=np.zeros(10)
        steps=0
        for epoch in range(1,201):
            order=gen.permutation(len(response))
            for i in range(0,len(order),batch):
                ids=order[i:i+batch]
                xb, yb=features[ids],response[ids]
                gradient=2*xb.T@(xb@b-yb)/len(ids)
                b-=.1/(1+steps)*gradient
                steps+=1
            distance=np.linalg.norm(b-target)
            if distance<.1: break
        sse=np.sum((features@b-response)**2)
        rows.append([batch,epoch,steps,sse,distance,distance<.1])
    return pd.DataFrame(rows,columns=['Batch','Epochs','Updates','SSE','Distance to OLS','Met tolerance'])

display(ps5_batch_check().round(3))''')
    prose(157, '''Batch size 1 takes 100 updates in a single epoch; a full batch takes just one. At the end of the first epoch the next rates are therefore 0.1/101 and 0.1/2. None of the five runs gets within 0.1 of the OLS coefficients in 200 epochs. A small final step need not mean a small gradient: the schedule itself can make progress slow. Try holding the rate fixed within an epoch. What else besides batch size was the original comparison changing?''')


def enrich(prose, run, ref, replace, attach):
    prose(5, '''### PS0 · implement the shortcuts by hand
**Independent practice, §§1.1–1.9.** Cover the code and work out the mean and the count for `[4, 5, 6, 7]`. Why use two passes? Until we have seen the last value, the threshold can still change. The maximum, by contrast, can be updated as we go. Start with a real observation, not zero: a list of negative numbers will expose the difference.''')
    run(5, '''def compute_average(lst):
    if not lst:
        return None
    total = 0
    for number in lst:
        total += number
    return total / len(lst)

def count_above_average(lst):
    average = compute_average(lst)
    if average is None:
        return None
    return sum(1 for x in lst if x > average)

def my_max(arr):
    if not arr:
        return None
    max_value = arr[0]
    for number in arr[1:]:
        if number > max_value:
            max_value = number
    return max_value

def count_frequencies(arr):
    freq_dict = {}
    for item in arr:
        if item in freq_dict:
            freq_dict[item] += 1
        else:
            freq_dict[item] = 1
    return freq_dict

xs = [4, 5, 6, 7]
print('Mean, strictly above:', compute_average(xs), count_above_average(xs))
counts = count_frequencies(['cat', 'dog', 'cat', 'bird'])
print('Most frequent first:', sorted(counts.items(), key=lambda pair: pair[1], reverse=True))
assert count_above_average([]) is None and count_above_average([2,2]) == 0
assert my_max([-5,-2,-4]) == -2 and my_max([4,7,2,9,1]) == 9
assert counts == {'cat':2,'dog':1,'bird':1} and count_frequencies([]) == {}''')
    prose(5, '''The strict comparison counts 6 and 7 but never counts a tie. An empty list has no mean; its frequency dictionary is simply empty. Sorting the `(label, count)` pairs by their second item ranks labels by popularity. Later a nearest-neighbour classifier will count labels in just this way.

**Search challenge.** The sheet asks for `-1` on failure, unlike the earlier `None`. Check for `-1` before using it: `arr[-1]` is a valid Python lookup. A failed `arr.index(target)` instead raises `ValueError`. Predict the two answers when 9 is the first element of the unsorted list.''')
    run(5, '''def linear_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1

def binary_search(arr, target):
    low, high = 0, len(arr)-1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

assert linear_search([10,22,35,47],35) == binary_search([3,5,7,9,11],7) == 2
for search in (linear_search, binary_search):
    assert search([],9) == search([1,3,7],9) == -1
    print(search.__name__, 'on unsorted input:', search([9,3,7,1],9))''')
    prose(5, '''Binary search first sees 3. It wrongly discards everything to its left, including 9. On a **sorted** list each step discards about half the remaining positions, giving logarithmic rather than linear worst-case time. Both loops use constant working space; recursive binary search by index would also need the stack of calls.

**Two ways to sort.** The bubble pass below mutates the original list. Stop when a complete pass makes no swaps. For merge sort, choose the left item on equality to retain the order of equal keys. Change `descending` and follow the same flag through both recursive calls.''')
    run(5, '''def bubble_sort(lst):
    for end in range(len(lst)-1,0,-1):
        swapped = False
        for j in range(end):
            if lst[j] > lst[j+1]:
                lst[j], lst[j+1] = lst[j+1], lst[j]
                swapped = True
        print('After a pass:',lst)
        if not swapped:
            break
    return lst

def merge_sort(arr, descending=True):
    if len(arr) < 2:
        return list(arr)
    cut = len(arr)//2
    left = merge_sort(arr[:cut],descending)
    right = merge_sort(arr[cut:],descending)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        take_left = left[i] >= right[j] if descending else left[i] <= right[j]
        if take_left:
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    return result + left[i:] + right[j:]

assert bubble_sort([4,1,3,2]) == [1,2,3,4]
items = [5,2,9,1,6]
print('Descending:',merge_sort(items))
assert merge_sort(items,False) == sorted(items) and merge_sort(items) == sorted(items,reverse=True)''')
    prose(5, '''The first swap produces `[1, 4, 3, 2]`; only after the full pass has 4 reached the end. `range(len(lst)-2)` would miss the last comparison. A sorted input now takes one pass, but a reversed list can still require quadratic work. Merge sort combines a linear amount of data per level across logarithmically many levels, at the cost of extra storage.''')
    attach(7, '''print('Rows versus entries:',len(M), M.size)
print('One column, two shapes:', M[:,1].shape, M[:,1:2].shape)
print('Explicit row:', v[None,:].shape)''')
    replace(12,'Check the normal equations by testing that no column correlates in sample cross-product with the residual.', 'Check that the residual has zero dot product with every design column. Without an intercept this need not mean zero centred sample correlation.')
    prose(11, '''### PS0 · from observed frequencies to conditional probabilities
**Which denominator?** A pass rate uses all attempts; the probability of a true case given a positive test uses only positive tests. First check the scale of the scatterplot. Each row of `cloud` is one observation, so use `rowvar=False`. The covariance in the last panel is 0.9 in the population, but correlation divides this by both marginal standard deviations.''')
    run(11, '''results = 'pass fail pass pass fail pass'.split()
print('Empirical pass rate:', results.count('pass') / len(results))
print('Covariance matrix:', np.cov(cloud, rowvar=False), sep='\\n')
print('Sample and population correlations:', np.corrcoef(cloud.T)[0,1], 0.9 / np.sqrt(2))
assert np.isclose(np.var(sample), np.std(sample,ddof=0)**2)

# PS0 §§2.7–2.8: independent events, then a different example with a rare class.
print('Independent?', np.isclose(.3 * .5, .15))
prevalence, sensitivity, specificity = .001, .99, .99
true_positive = sensitivity * prevalence
false_positive = (1-specificity) * (1-prevalence)
print(f'Probability of a true case given a positive test: {true_positive/(true_positive+false_positive):.2%}')''')
    prose(11, '''Out of 100,000 people the expected counts are 99 true positives and 999 false positives. That is why a sensitivity of 99% does not give a positive predictive value of 99%. The same base-rate issue matters for spam detection.

**PS0 §2.9.** Rows index X and columns index Y, both starting at zero. Compare the cell in the bottom right with the product of its row and column totals. To simulate, draw one of the four cells, then recover its row and column. Drawing the two coordinates separately from the marginals would impose independence.''')
    run(11, '''joint = np.array([[.1,.2],[.3,.4]])
assert (joint >= 0).all() and np.isclose(joint.sum(),1)
px, py = joint.sum(axis=1)[1], joint.sum(axis=0)[1]
print('P(X=1), P(Y=1):', px, py)
print('Joint versus independent product:',joint[1,1], px*py)
cell_ids = np.random.default_rng(42).choice(4,size=1000,p=joint.ravel())
rows, cols = np.unravel_index(cell_ids,joint.shape)
print('Observed proportions:', np.bincount(cell_ids,minlength=4).reshape(2,2)/len(rows), sep='\\n')
print('P(X=1 | Y=1), exact and simulated:',joint[1,1]/py, rows[cols==1].mean())''')
    prose(11, '''Here 0.4 differs from 0.7 × 0.6, so independence fails. Restricting to column 1 gives 0.4 / 0.6, or two thirds. The simulated proportion fluctuates because the number of selected draws and the number of successes are both random. Look for the same filtering step in [Midterm Mock 2](#w11).''')
    replace(44,'Test with a different-length input to reveal the dependency.', 'A shorter input can raise `IndexError`; a longer one can silently omit observations while still dividing by the full target length. Run the length check in the next section.')
    prose(48, '''### Why the test set must change length
The stricter threshold misses more spam but avoids an expensive false alarm. The price example instead measures squared distance: the errors are 10, −20 and 10. Their squares average to 200. Can a faulty loop still give that answer? The Week 1 poll uses the length of a separate three-row dataset to control the loop. Keep that length fixed but vary the inputs.''')
    run(48, '''def length_probe(predictions,targets):
    # Reproduce the poll's wrong loop bound without relying on a global variable.
    return sum((predictions[i]-targets[i])**2 / len(targets) for i in range(3))

def checked_mse(predictions,targets):
    a,b = np.asarray(predictions,dtype=float),np.asarray(targets,dtype=float)
    if a.ndim != 1 or a.shape != b.shape or a.size == 0:
        raise ValueError('Expected two equally long, non-empty vectors')
    return np.mean((a-b)**2)

for n_rows in (2,3,4):
    pred = [210,180,250,220][:n_rows]
    actual = [200,200,240,200][:n_rows]
    try:
        result = length_probe(pred,actual)
    except IndexError:
        result = 'IndexError'
    print(n_rows, 'rows · poll:',result,'· correct:',checked_mse(pred,actual))''')
    prose(48, '''With two rows there is no index 2. With four, the poll omits the final squared error yet divides by four. A three-row test passes accidentally. The shape guard also stops a column and a vector from broadcasting to a square matrix of errors.''')
    replace(49,'Why could the user become trapped?', 'What happens to “exit” when a menu is active? In this version it would be treated as an unknown option for one turn. A menu that stayed active on invalid input could trap the user.')
    prose(56, '''**PS2 · inverse check.** A CDF takes a value to a probability; `ppf` reverses that map. A 95th percentile has 5% above it. The standard library and SciPy should agree. The two histograms above need not match bin by bin, because their draws differ.''')
    run(56, '''from statistics import NormalDist
from math import erf, sqrt
z95 = NormalDist().inv_cdf(.95)
assert np.isclose(norm.ppf(.95),z95)
print('95th percentile:',z95,'· area below it:',(1+erf(z95/sqrt(2)))/2)''')
    prose(59, '''**PS2 Q4 · unequal means.** Hold five different means fixed throughout the experiment. Both estimators must see the same noisy draws. The uncertainty returned by `risks` is for each estimated risk, not the standard error of their paired difference.''')
    run(59, '''unequal_mu = np.random.default_rng(23).uniform(-3,3,5)
paired_risk, risk_se = risks(5, unequal_mu)
print('Fixed means:', unequal_mu)
print('Mean, shrinkage · risks:', paired_risk,'· Monte Carlo SEs:',risk_se)
print('Mean estimator benchmark d/n:',5/5)''')
    prose(59, '''For this vector shrinkage reduces the estimated risk from about 0.994 to 0.966. Moving the true vector away from zero makes a strong pull towards zero expensive. In the formula, a large squared length brings the multiplier closer to one. One simulated vector cannot establish a theorem about every possible mean.''')
    neighbours(prose, run)
    optimisation(prose,run,ref,replace)
    attach(181, '''The input length is `len(x)`, not necessarily `nh[0]`. The two-layer test has two inputs and three first-layer units, so the first weight matrix alone is 3 × 2. The distinction is easy to miss here because the five-layer example has five inputs and five first-layer units.''')
    attach(189, '''`nn.Linear(p, q)` stores a weight of shape `(q, p)` and a bias of length `q`. Use `.item()` for a single number. To inspect a whole tensor without tracking it in the graph, use `.detach().cpu().numpy()`.''')
    attach(207, '''To repair the script’s plot labels without changing its mathematics, bind `step0, step1, step2, step3 = x, r, s, t` after computing all four arrays. The independent plot below names the stages directly.''')
    replace(211,'study-guide calculation','Lecture 9 exercise')
    replace(212,'Study-guide scalar fraction:', '600 × 400 exercise · scalar fraction:')
    replace(234,'print("Conditional:", Y[mask].mean(),', 'assert mask.any(), "The conditional sample is empty"\nprint("Conditional:", np.mean(Y[mask]),')
