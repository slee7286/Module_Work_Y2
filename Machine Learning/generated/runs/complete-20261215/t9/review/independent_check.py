from pathlib import Path
from zipfile import ZipFile
import numpy as np
import torch
from torch import nn

# Set this to the PS7 archive location.
archive = Path("../snapshot/tutorials/2026-11-26_08/weights.zip")
width = [5, 5, 4, 3, 5, 1]             # include the input
net = nn.Sequential(
    nn.Linear(5, 5), nn.ReLU(),
    nn.Linear(5, 4), nn.Sigmoid(),
    nn.Linear(4, 3), nn.ReLU(),
    nn.Linear(3, 5), nn.Sigmoid(),
    nn.Linear(5, 1), nn.ReLU()
).double()
params = []
with ZipFile(archive) as data, torch.no_grad():
    for k, (p, q) in enumerate(zip(width, width[1:])):
        with data.open(f"layer{k+1}.csv") as f:
            table = np.loadtxt(f, delimiter=",", skiprows=1, ndmin=2)
        assert table.shape == (q, p + 1)
        W, b = table[:, :-1], table[:, -1]
        params.append((W, b))
        net[2*k].weight.copy_(torch.from_numpy(W))
        net[2*k].bias.copy_(torch.from_numpy(b))

x = np.array([0.1, -0.2, 0.3, -0.4, 0.5])
net.zero_grad(set_to_none=True)
yhat = net(torch.from_numpy(x)).squeeze()
loss = (yhat - 4).square() / 2
loss.backward()
G = net[0].weight.grad.detach().numpy().copy()
print(yhat.item(), loss.item(), G)

def manual(v):
    states, slopes = [v], []
    for k, (W, b) in enumerate(params):
        z = W.dot(states[-1]) + b
        if k in (1, 3):
            a = 1 / (1 + np.exp(-z))
            slopes.append(a * (1 - a))
        else:
            a = z.clip(min=0)
            slopes.append(z > 0)
        states.append(a)
    return states, slopes

states, slopes = manual(x)
np.testing.assert_allclose(yhat.item(), states[-1].item(), atol=1e-14, rtol=0)
u = states[-1] - 4
for k in range(4, -1, -1):
    d = u * slopes[k]
    if k == 0:
        B = d[:, None] * x[None, :]
    u = params[k][0].T.dot(d)

def objective():
    return (manual(x)[0][-1].item() - 4)**2 / 2

A = params[0][0]
H = np.empty(A.shape)
h = 1e-4
for index in np.ndindex(A.shape):
    w = A[index]
    try:
        A[index] = w + h
        plus = objective()
        A[index] = w - h
        minus = objective()
    finally:
        A[index] = w
    H[index] = (plus - minus) / (2*h)
for ref, tol in [(B, 1e-14), (H, 1e-10)]:
    print(np.max(np.abs(G - ref)))
    np.testing.assert_allclose(G, ref, atol=tol, rtol=0)

import json
np.set_printoptions(precision=15)
print('manual gradients',B,'central differences',H)
print('torch version',torch.__version__,np.__version__)
trace=[]
for k,(W,b) in enumerate(params):
    z=W@states[k]+b
    print(k+1,z,states[k+1],net[2*k].bias.grad)
    trace.append(dict(z=z.tolist(),a=states[k+1].tolist(),delta=net[2*k].bias.grad.tolist()))
print('params',sum(t.numel() for t in net.parameters()))
print('max diff. by pair',abs(B-H).max(),abs(B-G).max(),abs(G-H).max())
print('largest diff. location',np.unravel_index(abs(B-H).argmax(),B.shape))
print('example 11')
for dh in [0.01,1e-4]:
    w=A[0,0]; A[0,0]=w+dh;P=objective();A[0,0]=w-dh;M=objective();A[0,0]=w;print(dh,P,M,(P-M)/(2*dh))
print(sum((a+1)*b for a,b in zip([784,512,512],[512,512,10])))
print(60000//64,60000%64,60000/64)
print(2*(2+1)*2+1*(2+1), 2-0.01*(-12),3-0.01*(-8))
print(np.array([1.0,2.0]) @ np.array([[1,1],[1,-1]]))
print('network1')
tiny=nn.Sequential(nn.Linear(2,2),nn.ReLU(),nn.Linear(2,2),nn.ReLU(),nn.Linear(2,1))
with torch.no_grad():
    for l,m,v in [(0,[[1,1],[1,-1]],[0,0]),(2,[[1,-1],[1,1]],[0,-4]),(4,[[2,1]],[0])]:
        tiny[l].weight.copy_(torch.tensor(m));tiny[l].bias.copy_(torch.tensor(v))
val=tiny(torch.tensor([1.,2.]));err=(val-4)**2;err.backward();print(val,err,[p.grad for p in tiny.parameters()]);print('output step',(2-0.01*12),(3-0.01*8))
Path('review/calculations.json').write_text(json.dumps(dict(trace=trace,yhat=yhat.item(),loss=loss.item(),B=B.tolist(),H=H.tolist(),G=G.tolist(),max_abs=[abs(B-H).max(),abs(B-G).max(),abs(G-H).max()]),indent=2))
