import numpy as np

# === Initialization ===
a = np.array([1, 2, 3])
a
type(a)
type(a[1])

b = np.array([(1.5, 2, 3), (4, 5, 6)], dtype=float)

c = np.array([[(1.5, 2, 3), (4, 5, 6)], [(3, 2, 1), (4, 5, 6)]], dtype=float)
c.shape  # common attribute
c.sum()  # common method
type(c)

np.zeros((3, 4))                    # Create an array of zeros
np.ones((2, 3, 4), dtype=np.int16)  # Create an array of ones
np.arange(10, 26, 1)                # Create an array of evenly spaced values
np.linspace(0, 2, 9)                # Create an array of evenlyspaced values
np.full((2, 3), 7)                  # Create a constant array
np.eye(5)                           # Create a 2X2 identity matrix
np.random.random((2, 2))            # Create an array with random values
np.empty((3, 2))                    # Create an empty array

# === Some Linear Algebra ===
a = np.array([1, 3, 5])
b = np.array([2, 4, 6])
np.dot(a, b)
result = np.inner(a, b)
# solve a linear system
A = np.array([[2, 4], [6, 8]])
b = np.array([5, 6])
x = np.linalg.solve(A, b)
np.dot(np.linalg.inv(A), A)
np.matmul(np.linalg.inv(A), A)
np.linalg.inv(A) * A
np.matmul(np.linalg.inv(A), b)

# === example: OLS by hand ===
n = 2000
p = 5
X = np.random.normal(loc=0, scale=1, size=(n, p))
beta = np.linspace(0, p-1, p)
error = np.random.normal(loc=0, scale=1, size=(n, 1)).flatten()
y = np.matmul(X, beta) + error
betahat = np.linalg.solve(np.matmul(X.T, X), np.matmul(X.T, y))

# === Inspecting an array ===
a = np.array([[1, 2, 3], [4, 5, 6]], dtype=float)
a.shape      # dimensions of the array, e.g. (2, 3)
a.ndim       # number of dimensions (axes)
a.size       # total number of elements
a.dtype      # data type of the elements
a.itemsize   # size in bytes of each element
len(a)       # length of the first axis
a.astype(np.int64)  # cast to a different data type

# === Indexing, slicing and selection ===
a = np.arange(10)
a[2]            # single element
a[2:5]          # slice (elements 2, 3, 4)
a[-1]           # last element
a[::2]          # every second element
a[::-1]         # reversed array
M = np.arange(12).reshape(3, 4)
M[1, 2]         # element in row 1, column 2
M[0, :]         # first row
M[:, 1]         # second column
M[0:2, 1:3]     # sub-block of rows 0-1 and columns 1-2
# boolean / mask indexing (very common for filtering data and labels)
mask = a > 5
a[mask]                 # keep only elements greater than 5
a[a % 2 == 0]           # keep even elements
a[(a > 2) & (a < 8)]    # combine conditions with & (and), | (or), ~ (not)
# fancy indexing with an array of indices
idx = np.array([0, 2, 4])
a[idx]                  # select elements at positions 0, 2 and 4

# === Reshaping and rearranging an array ===
a = np.arange(12)
a.reshape(3, 4)            # reshape to a 3x4 array
a.reshape(3, -1)           # -1 lets numpy infer the remaining dimension
a.reshape(4, 3).T          # transpose (swap axes)
a.reshape(3, 4).flatten()  # flatten to 1D (returns a copy)
a.reshape(3, 4).ravel()    # flatten to 1D (returns a view when possible)
# add / remove dimensions (needed to make shapes line up for ML models)
v = np.array([1, 2, 3])
v[:, np.newaxis]              # shape (3, 1): turn a row into a column
v[np.newaxis, :]             # shape (1, 3): explicit row vector
np.expand_dims(v, axis=0)    # same as adding a new axis
np.squeeze(v[:, np.newaxis]) # remove axes of length 1

# === Stacking and splitting arrays ===
a = np.array([1, 2, 3])
b = np.array([4, 5, 6])
np.concatenate([a, b])              # join 1D arrays end to end
np.vstack([a, b])                   # stack as rows -> shape (2, 3)
np.hstack([a, b])                   # stack horizontally -> shape (6,)
np.column_stack([a, b])             # columns -> shape (3, 2)
np.stack([a, b], axis=0)            # stack along a new axis
M = np.arange(12).reshape(3, 4)
np.concatenate([M, M], axis=0)      # stack matrices on top of each other
np.concatenate([M, M], axis=1)      # stack matrices side by side
np.split(a, 3)                      # split into 3 equal parts
np.hsplit(M, 2)                     # split columns into 2 groups

# === Element-wise math and ufuncs ===
a = np.array([1.0, 2.0, 3.0])
b = np.array([4.0, 5.0, 6.0])
a + b          # element-wise addition (also -, *, /, **)
a * 2          # scalar broadcasting
np.exp(a)      # exponential (used in softmax, logistic function)
np.log(a)      # natural log (used in log-likelihood, cross-entropy)
np.log1p(a)    # log(1 + x), numerically stable for small x
np.sqrt(a)     # square root
np.power(a, 2) # element-wise power
np.abs(a - b)  # absolute value
np.sign(a)     # sign of each element
np.round(a, 2) # round to 2 decimals
np.floor(a)    # round down
np.ceil(a)     # round up

# === Aggregations and the axis argument ===
# max / min of a vector (and where the extreme value sits)
v = np.array([3.0, 7.0, 1.0, 5.0])
np.max(v)        # largest element (same as v.max())
np.min(v)        # smallest element (same as v.min())
np.argmax(v)     # index of the largest element
np.argmin(v)     # index of the smallest element
np.ptp(v)        # peak-to-peak range: max - min
np.maximum(v, 4) # element-wise max against a value/array
np.minimum(v, 4) # element-wise min against a value/array
M = np.arange(12).reshape(3, 4).astype(float)
M.sum()              # sum of all elements
M.sum(axis=0)        # column sums (collapse rows) -> shape (4,)
M.sum(axis=1)        # row sums (collapse columns) -> shape (3,)
M.mean(axis=0)       # column means (feature means)
M.std(axis=0)        # column standard deviations
M.var(axis=0)        # column variances
M.min(axis=0)        # column minimums
M.max(axis=0)        # column maximums
M.cumsum(axis=0)     # cumulative sum along rows
M.prod(axis=1)       # product along columns
# argmax / argmin: index of the extreme value (used to pick predicted class)
scores = np.array([[0.1, 0.7, 0.2], [0.8, 0.1, 0.1]])
np.argmax(scores, axis=1)   # predicted class for each row
np.argmin(scores, axis=1)
# keepdims keeps the reduced axis so broadcasting still works
M - M.mean(axis=1, keepdims=True)   # subtract each row's mean

# === Conditional and set-style selection ===
a = np.array([-2, -1, 0, 1, 2])
np.where(a > 0, a, 0)        # keep positive values, replace the rest with 0
np.clip(a, -1, 1)            # clip values into the range [-1, 1]
np.nonzero(a)                # indices of non-zero elements
np.unique(np.array([1, 1, 2, 3, 3, 3]))             # unique values
np.unique([1, 1, 2, 3], return_counts=True)         # values + counts
np.isnan(np.array([1.0, np.nan]))          # detect missing values
np.isinf(np.array([1.0, np.inf]))          # detect infinities
np.nan_to_num(np.array([np.nan, np.inf]))  # replace nan/inf with numbers

# === Sorting ===
a = np.array([3, 1, 2])
np.sort(a)         # sorted copy
np.argsort(a)      # indices that would sort the array
a[np.argsort(a)]   # sort using the index array

# === More linear algebra for ML ===
A = np.array([[2.0, 1.0], [1.0, 3.0]])
np.outer(np.array([1, 2]), np.array([3, 4])) # outer product
A @ A                       # matrix multiplication with the @ operator
np.linalg.norm(A)           # Frobenius norm
np.linalg.norm(A, axis=1)   # row norms
np.linalg.matrix_rank(A)    # rank of a matrix
np.trace(A)                 # sum of the diagonal
np.diag(A)                  # extract the diagonal
np.linalg.det(A)            # determinant
np.linalg.pinv(A)           # Moore-Penrose pseudo-inverse
np.linalg.eig(A)            # eigenvalues, eigenvectors
np.linalg.svd(X, full_matrices=False)   # singular value decomp -> (U, S, Vt)

# === Broadcasting ===
# broadcasting lets arrays of different shapes combine without loops
X = np.ones((3, 4))
col = np.array([1, 2, 3])          # shape (3,)
row = np.array([10, 20, 30, 40])   # shape (4,)
X + col[:, np.newaxis]             # add a value to each row
X + row                            # add a value to each column

# === Random numbers (reproducibility) ===
rng = np.random.default_rng(seed=42)   # modern recommended generator
rng.normal(0, 1, size=(2, 3))          # normal samples
rng.uniform(0, 1, size=5)              # uniform samples
rng.integers(0, 10, size=5)            # random integers
rng.permutation(10)                    # random permutation of 0..9
# legacy interface (still often used)
np.random.seed(0)                      # set the global seed
np.random.rand(2, 3)                   # uniform [0, 1)
np.random.randn(2, 3)                  # standard normal
np.random.randint(0, 10, size=5)       # random integers
