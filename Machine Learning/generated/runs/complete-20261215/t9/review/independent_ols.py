import numpy as np
rng = np.random.default_rng(0)
n, p = 100, 4                     # illustrative sizes
X = rng.random((n, p))            # independent U[0,1) draws
beta_true = np.arange(1, p+1, dtype=float)
eps = rng.normal(size=n)          # mean 0, standard deviation 1
y = X @ beta_true + eps
b_ols = np.linalg.lstsq(X, y, rcond=None)[0]

def mse(b):
    r = X @ b - y
    return float(r @ r) / X.shape[0]

def grad(b):
    return (2 / X.shape[0]) * (X.T @ (X @ b - y))

H = (2 / n) * (X.T @ X)
b0 = np.zeros(X.shape[1])
b_newton = b0 - np.linalg.solve(H, grad(b0))

b = b0.copy()
alpha = 1 / np.linalg.eigvalsh(H)[-1]
limit, tol = 10_000, 0.01
history = np.zeros(limit + 1)
i = 0
history[i] = mse(b)
while np.linalg.norm(b - b_ols) > tol and i < limit:
    b -= alpha * grad(b)
    i += 1
    history[i] = mse(b)
history = history[:i+1]
print(i, history[0], history[-1], np.linalg.norm(b - b_ols))

print('OLS',b_ols,'Newton',b_newton,'diff',np.linalg.norm(b_newton-b_ols),'hist',len(history),'mse opt',mse(b_ols),'true error',np.linalg.norm(b-beta_true),'alpha',alpha)
assert np.allclose(b_newton,b_ols) and len(history) == i+1
print('grid examples',np.arange(1,5,2),np.linspace(0,1,10))
print('dense',10**6*10**6,10**6*10**6*8)
u=np.array([-2.,0.,3.]);s=1/(1+np.exp(-u));print('activation',s,s*(1-s),np.maximum(u,0),np.max(u,0),(u>0).astype(float))
W=np.ones((4,5));x=np.ones(5);c=np.arange(4);print('W @ a + b', (W @ x + c).shape)
for f in (lambda: W.T @ x + c,lambda:W @ (x+c), lambda: W + x + c):
    try: f();raise AssertionError('shape error expected')
    except ValueError as e: print('shape error',str(e)[:60])
try:
    Y=np.zeros((1,1)); Y[0,0]=np.ones(1)
except Exception as e: print('array to scalar:',type(e).__name__,str(e))
X1=np.arange(1,5).reshape(2,2);print('prod', X1@X1,X1*X1,X1.sum(axis=0))
print('n parameters',512*(784+1)+512*(512+1)+10*(512+1))
print('batch count',divmod(60000,64), 938%4)
print('SGD checkpoints',2*(2-5),2*2*(2-5))
