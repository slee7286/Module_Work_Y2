from middle import *
start(8,'Reuse computations: from Fibonacci to backpropagation','23–26 November · PS7 · Neural networks I and II')
md('''### Cache rather than recompute
The recursive implementation recomputes F(n−2) through two routes. The iterative version keeps just the last two results. Compare the number of additions instead of dividing by sub-microsecond timings: a timer can report zero even when work took place. For n ≥ 1 the recursive count is F(n+1)−1 and the iterative one n−1. Backpropagation similarly reuses stored intermediate values.''')
py('''def fib(n):
    if n<=1:return n
    a,b=0,1
    for _ in range(2,n+1): a,b=b,a+b
    return b
print('n · value · recursive additions · iterative additions')
for n in [5,10,20,40]: print(n,fib(n),fib(n+1)-1,n-1)''')
source(next(T.glob('*_08/ps7_sol_1.py')),'PS7 Q1. The full benchmark measures recursive and iterative runtime for each n, then plots absolute cost and the ratio. Counting operations separates algorithmic growth from machine noise.')
md('''### The small classroom network
For x=(1,2), use two hidden ReLU layers, a linear output and target 4. Cache pre-activations before applying the nonlinearity. When a pre-activation is negative the local ReLU derivative is zero; use zero at the kink too. Count biases when counting parameters.''')
py('''x=np.array([1.,2.]); W=np.array([[1.,1.],[1.,-1.]])
V=np.array([[1.,-1.],[1.,1.]]); out=np.array([2.,1.])
h1=np.maximum(W@x,0); h2=np.maximum(V@h1+[0,-4],0); pred=out@h2
print('Hidden vectors:',h1,h2,'output:',pred,'squared loss:',(pred-4)**2)
print('Parameters with biases:',sum(w.size+len(w) for w in [W,V,out[None,:]]))
grid=np.linspace(-5,5,201)
for f,label in [(expit,'Sigmoid'),(np.tanh,'Tanh'),(lambda x:np.maximum(x,0),'ReLU')]:
    plt.plot(grid,f(grid),label=label)
plt.legend();plt.xlabel('Pre-activation');plt.ylabel('Activation');plt.show()''')
md('''### Tutorial 8 · line by line
On p. 9 the two gradients are negative. Predict the sign of each change before calculating the new weights. On pp. 10–13 the order matters: compute a weighted sum, add its bias, then apply the **current** layer’s activation. The sigmoid should increase with its input. ReLU takes a maximum separately at every coordinate, not a maximum over the vector.''')
py('''initial=np.array([2.,3.]); gradient=np.array([-12.,-8.])
print('After one SGD update:',initial-.01*gradient)
test=np.array([-2.,0.,2.])
print('Sigmoid:',1/(1+np.exp(-test)))
print('ReLU:',np.maximum(0,test),'· derivative:',(test>0).astype(float))
assert np.allclose(expit(test),1/(1+np.exp(-test)))''')
md('''### Five layers with the supplied weights
Each literal below contains the rows of one `layer*.csv` in `weights.zip`, including the last bias column. The first layer maps five inputs to five hidden units. The next widths are 4, 3, 5 and 1. Matrix rows are **output** units. The original random two-layer test uses a different input dimension: it is a shape check, not the fitted network.''')
z=zipfile.ZipFile(next(T.glob('*_08/weights.zip')));data=[z.read(f'layer{j}.csv').decode().replace('\r','').strip() for j in range(1,6)]
py('layer_csv = [\n'+',\n'.join('"""'+s+'"""' for s in data)+'''\n]
arrays=[pd.read_csv(io.StringIO(s)).to_numpy() for s in layer_csv]
weights=[a[:,:-1].copy() for a in arrays]; biases=[a[:,-1].copy() for a in arrays]
x7=np.array([.1,-.2,.3,-.4,.5])
print([W.shape for W in weights])''')
py('''def forward(w,b,x):
    a=[x]; z=[]
    for i,(W,B) in enumerate(zip(w,b)):
        z.append(W@a[-1]+B)
        a.append(np.maximum(z[-1],0) if i%2==0 else expit(z[-1]))
    return a,z
acts,zs=forward(weights,biases,x7)
for i,h in enumerate(acts):print(i,h)
assert np.isclose(acts[-1].item(),.30069756)''')
md('''### Three ways to check the first-layer gradient
Here the loss is **half** the squared error, unlike the small classroom example. Its output derivative is prediction minus target. For each layer multiply the incoming derivative by the activation derivative. The weight gradient is the outer product of this delta and the preceding activation; the bias gradient is delta. Propagate with the **transpose** of the weight matrix. Before reading the result, use the first activation to predict which rows of the first gradient must vanish.''')
py('''def backward(w,a,z,target):
    incoming=a[-1]-target; grads=[]
    for i in reversed(range(len(w))):
        local=(z[i]>0) if i%2==0 else a[i+1]*(1-a[i+1])
        delta=incoming*local
        grads.append((np.outer(delta,a[i]),delta.copy()))
        incoming=w[i].T@delta
    return grads[::-1]
manual=backward(weights,acts,zs,4.)
def loss_at(index,h):
    w=[v.copy() for v in weights]; w[0][index]+=h
    value=forward(w,biases,x7)[0][-1].item()
    return .5*(value-4)**2
W1=weights[0];numeric=np.zeros_like(W1);eps=1e-4
for index in np.ndindex(W1.shape):
    numeric[index]=(loss_at(index,eps)-loss_at(index,-eps))/(2*eps)
print('Manual derivative:');print(manual[0][0])
print('Maximum gap to central differences:',abs(manual[0][0]-numeric).max())
assert np.allclose(manual[0][0],numeric,atol=1e-9)''')
md('''Rows three and four are zero for this input, not necessarily for the entire population. A finite difference requires two passes per weight and can straddle a ReLU kink. Using `.item()` converts the single-element output to a scalar before assigning a derivative into a scalar slot.

**Tutorial 8 · check your answers against the PS7 file**

| Page | Completed operation and reason |
|:---|:---|
| 10–11 | A, B. `1 / (1 + np.exp(-x))` increases; `np.maximum(0,x)` keeps the positive part elementwise. |
| 12–13 | A, C. `weights[l] @ a + biases[l]` gives one pre-activation per output. Apply `activation(z, act[l])` to that vector. |
| 14–15 | A, B. `np.zeros_like(W1)` matches the weight matrix. The difference `L_plus - L_minus` spans **two** step lengths, so divide by `2*h`. |
| 16–17 | A, C. Write `W1[i,j] = original` before moving on if you changed the matrix in place. Use `(x > 0).astype(float)` so the chosen slope at zero is zero. |
| 18 | A. The half in the loss cancels the factor two, leaving `a[-1] - y`. |
| 19 | D. `np.outer(delta,a[l])` has the weight matrix’s orientation; the bias gradient is `delta`. For l > 0 multiply `weights[l].T @ delta` by the preceding activation derivative. |

The live version uses a fresh copy for each perturbation. Try changing one local derivative in `backward` and see which check fails first.''')
source(next(T.glob('*_08/ps7_sol_2.py')),'PS7 Q2. Read activation, random test, CSV loading, central differences and reverse recursion in order. The file expects five loose CSVs. The live version above embeds them and avoids mutating the input weights.')
start(9,'PyTorch checks, then structure without labels','30 November–3 December · Problem Set 8 · Lecture 9')
md('''### Autograd is an independent check
Make a `Sequential` model in double precision. Initialising under `no_grad` copies the same parameters rather than building a graph for that copy. Unlike resetting a Python variable, `backward()` accumulates gradients. Clear them before a new experiment. Compare **every** layer, including bias gradients.''')
py('''modules=[]
for i,(W,b) in enumerate(zip(weights,biases)):
    layer=nn.Linear(W.shape[1],W.shape[0],dtype=torch.float64)
    with torch.no_grad():
        layer.weight.copy_(torch.from_numpy(W)); layer.bias.copy_(torch.from_numpy(b))
    modules.extend([layer, nn.ReLU() if i%2==0 else nn.Sigmoid()])
net=nn.Sequential(*modules);net.zero_grad(set_to_none=True)
pred=net(torch.from_numpy(x7)); (.5*(pred-4).square().sum()).backward()
print('PyTorch prediction:',pred.item(),'· first-layer max difference:',
      np.max(np.abs(net[0].weight.grad.numpy()-numeric)))
assert np.isclose(pred.item(),acts[-1].item())
for layer,(dw,db) in zip(net[::2],manual):
    np.testing.assert_allclose(layer.weight.grad.numpy(),dw,atol=1e-12)
    np.testing.assert_allclose(layer.bias.grad.numpy(),db,atol=1e-12)''')
md('''### Trace the FashionMNIST cheat sheet without a download
A batch of 28 × 28 greyscale images becomes a matrix with 784 columns. The two 512-unit hidden layers feed ten class scores. Below, two **synthetic shape probes** check the mechanics; they are not images from the training set and no test accuracy is claimed. With one true class, `CrossEntropyLoss` takes logits and integer labels. Applying softmax first changes the objective. `LogSoftmax` then `NLLLoss` gives the equivalent calculation.''')
py('''torch.manual_seed(9)
model=nn.Sequential(nn.Flatten(),nn.Linear(784,512),nn.ReLU(),nn.Linear(512,512),nn.ReLU(),nn.Linear(512,10))
images=torch.zeros(2,1,28,28);images[1,0,5:18,10:15]=1
labels=torch.tensor([0,1]); logits=model(images)
loss=nn.CrossEntropyLoss()(logits,labels)
assert torch.allclose(loss,nn.NLLLoss()(logits.log_softmax(1),labels))
print('Trainable scalars:',sum(p.numel() for p in model.parameters()),'· logits:',logits.shape)
for temperature in [.1,1.,3.]:
    print('Temperature:',temperature,'· largest probability:',(logits[1]/temperature).softmax(0).max().item())
optim=torch.optim.SGD(model.parameters(),lr=.01)
optim.zero_grad();loss.backward();optim.step();model.eval()
with torch.no_grad():print('One step: loss on the same probes',loss.item(),'→',nn.CrossEntropyLoss()(model(images),labels).item())''')
md('''With lower temperature the highest logit gets more probability but the winning class stays the same. `train()` and `eval()` change layers such as dropout; `no_grad()` separately stops graph recording. To fine-tune only the head, freeze the feature extractor **before** creating the optimiser. Accumulating gradients across mini-batches should weight each batch by its observation count, particularly for a short final batch. Save a `state_dict` to persist learned parameters, then load into the same architecture. The complete sheet below contains the optional download, training, checkpoint and prediction workflow; it is intentionally not executed here.''')
md('''### One update, two batches
The sheet divides each mean loss by the accumulation count. That works for a full group of equal-sized batches. If the last batch is shorter, weight by its share of observations instead. Here we split three probes into two batches and compare the accumulated gradient to the full-batch gradient. This check uses a deterministic network without dropout or batch-dependent normalisation.''')
py('''from torch.utils.data import DataLoader, TensorDataset
probes=torch.cat([images,images[1:].flip(-1)])
targets=torch.tensor([0,1,2])
loader=DataLoader(TensorDataset(probes,targets),batch_size=2,shuffle=False)
model.train()
optim.zero_grad(set_to_none=True)
nn.CrossEntropyLoss()(model(probes),targets).backward()
whole=[p.grad.clone() for p in model.parameters()]
optim.zero_grad(set_to_none=True)
for xb,yb in loader:
    print('Batch size:',len(yb),'· weight:',round(len(yb)/len(targets),3))
    loss=nn.CrossEntropyLoss(reduction='sum')(model(xb),yb)
    (loss/len(targets)).backward()
for p,full_grad in zip(model.parameters(),whole):
    torch.testing.assert_close(p.grad,full_grad,rtol=1e-4,atol=1e-6)
print('Largest gradient difference:',max((p.grad-g).abs().max().item() for p,g in zip(model.parameters(),whole)))
optim.step(); optim.zero_grad(set_to_none=True)''')
md('''### Freeze a feature extractor, then reload a prediction
For the PS8 bonus, distinguish a frozen extractor from a fully trainable network. The first layers below are **not** a pretrained vision model: the purpose is to test which parameters change. Inspect the classifier before and after one step. Save its parameters to memory, reconstruct the same architecture and compare predictions on one image. `unsqueeze(0)` restores the batch axis. The loader and checkpoint stay in memory.''')
py('''from copy import deepcopy
for layer in model[:-1]:layer.requires_grad_(False)
head_opt=torch.optim.SGD(model[-1].parameters(),lr=.01)
before=[p.detach().clone() for p in model.parameters()]
head_opt.zero_grad();nn.CrossEntropyLoss()(model(probes),targets).backward();head_opt.step()
changed=[not torch.equal(p,old) for p,old in zip(model.parameters(),before)]
print('Updated parameters:',[name for (name,_),flag in zip(model.named_parameters(),changed) if flag])
assert not any(changed[:-2]) and any(changed[-2:])
stream=io.BytesIO();torch.save(model.state_dict(),stream);stream.seek(0)
restored=deepcopy(model)
for layer in restored:
    if isinstance(layer,nn.Linear):layer.reset_parameters()
restored.load_state_dict(torch.load(stream,weights_only=True))
model.eval();restored.eval()
with torch.no_grad():
    single=probes[0].unsqueeze(0)
    torch.testing.assert_close(restored(single),model(single))
    probs=restored(single).softmax(1)
    print('Class index:',probs.argmax(1).item(),'· total probability:',round(probs.sum().item(),5))''')
md('''Only the final weight and bias should change. Reloading checks the model state, not the optimiser or the random-number state. A prediction on a synthetic probe tests the pipeline, not accuracy on clothing. In the reference, the test loop weights each mean loss by the number of observations before averaging. For binary labels use a single logit with `BCEWithLogitsLoss`; for an unrestricted continuous target use a linear output with a regression loss.''')
cheat=zipfile.ZipFile(next(T.glob('*_08/cheatsheet.zip')))
ref('PyTorch · cheatsheet.py · complete FashionMNIST workflow',cheat.read('cheatsheet.py').decode(),'Setup and devices → tensors → gradients → two loading strategies → architecture → losses → training and testing → saving and class predictions. The extra dependencies here are torchvision and a local FashionMNIST download.')
md('''### Lloyd's algorithm: which block changed?
Assign every observation to its closest centre and then take the mean within each cluster. Recompute the within-cluster sum of squares (WCSS) **after** both steps. Since each step minimises over one block with the other held fixed, loss cannot rise. This independent implementation fills the k-means coding topic listed on the study guide; no standalone k-means script was present.''')
ref('Lecture 9 notes · one k-means update', '''d2 = ((X[:, None, :] - centres[None, :, :])**2).sum(axis=2)
labels = d2.argmin(axis=1)
centres = np.stack([X[labels == j].mean(axis=0) for j in range(k)])
wcss = ((X - centres[labels])**2).sum()''','The new axes produce all observation–centre pairs. Sum over features, minimise over centres, then average rows within each group. If a group is empty there is no mean. The loop below checks that case.')
py('''def lloyd(X,centres):
    X=np.asarray(X,float);centres=np.asarray(centres,float);last=None;losses=[]
    for _ in range(100):
        dist=((X[:,None,:]-centres[None,:,:])**2).sum(axis=2)
        labels=dist.argmin(axis=1)
        if np.array_equal(labels,last): break
        if len(np.unique(labels))!=len(centres):raise ValueError('Empty cluster: restart')
        centres=np.array([X[labels==j].mean(0) for j in range(len(centres))])
        losses.append(((X-centres[labels])**2).sum());last=labels.copy()
        print('Labels',labels,'· centres',centres.ravel(),'· WCSS',round(losses[-1],4))
    assert np.all(np.diff(losses)<=1e-12)
    return losses[-1]
assert np.isclose(lloyd(np.array([0,2,3,9,10,12])[:,None],[[0],[2]]),28/3)
rectangle=[[0,0],[0,1],[4,0],[4,1]]
assert lloyd(rectangle,[[2,0],[2,1]])==16
assert lloyd(rectangle,[[0,.5],[4,.5]])==1''')
md('''The two rectangle fits stop immediately at different costs. Random restarts can help but do not certify global optimality. On the household example, scaling by an income SD of £20,000 and an age SD of 15 years changes the distance metric. For word counts, a different choice is to ignore magnitude and compare direction.''')
py('''households=np.array([[30000,25],[30500,70],[32000,27]])
for units in [[1,1],[20000,15]]:
    print('Distances from A to B and C:',np.linalg.norm((households[1:]-households[0])/units,axis=1))
docs=np.array([[4,2,0],[12,6,0],[0,1,5]])
unit=docs/np.linalg.norm(docs,axis=1,keepdims=True)
print('Cosines with first document:',unit@unit[0])''')
md('''### PCA and the two sides of an SVD
For centred X, the right singular vectors are directions in feature space; scores are X times those directions. NumPy returns the directions as **rows** of `Vt`. With the reduced factorisation, multiplying U by the vector of singular values scales each column. The lecture's four points provide an exact check: 32 of the 40 squared units lie along the leading component.''')
py('''def pca_svd(X):
    mean=X.mean(0); U,s,Vt=np.linalg.svd(X-mean,full_matrices=False)
    return mean,Vt,s,U*s
def rebuild(factors,r):
    mean,Vt,s,scores=factors
    return mean+scores[:,:r]@Vt[:r]
X=np.array([[3,1],[1,3],[-3,-1],[-1,-3]])
factors=pca_svd(X);s=factors[2]; approx=rebuild(factors,1)
print('Squared singular values:',s**2,'· shares:',s**2/(s@s));print(approx)
assert np.isclose(np.sum((X-approx)**2),8)
assert np.allclose(rebuild(factors,2),X)''')
md('''### Read the Gaussian and circle demonstrations together
A principal direction and its negative represent the same axis. In the Gaussian plot arrows are scaled by three sample standard deviations. In the circle example, the first orthogonal map preserves length, the diagonal scales coordinates and the last orthogonal map gives the final orientation. The script uses a different matrix from the slide and calls undefined `step0` through `step3`; the actual variables are `x, r, s, t`.''')
py('''cloud=np.random.RandomState(0).multivariate_normal([1,-.5],[[8,.4],[.4,1]],500)
mean,Vt,s,scores=pca_svd(cloud)
fig,ax=plt.subplots(1,2,figsize=(10,4));ax[0].scatter(*cloud.T,s=6,alpha=.4)
for v,size in zip(Vt,s):ax[0].arrow(*mean,*(v*3*size/np.sqrt(len(cloud)-1)),width=.055,color='darkred')
ax[0].axis('equal');ax[0].set_title('Gaussian cloud and principal directions')
M=np.array([[2,1],[1,3]]);U,s,Vt=np.linalg.svd(M)
angles=np.arange(12)*2*np.pi/12;circle=np.stack([np.cos(angles),np.sin(angles)])
r=Vt@circle;scaled=np.diag(s)@r;rotated=U@scaled
assert np.allclose(rotated,M@circle)
for cloud2,label in zip([circle,scaled,rotated],['Input','Stretch','Final']):ax[1].scatter(*cloud2,label=label)
ax[1].axis('equal');ax[1].legend();ax[1].set_title('Same twelve points');plt.tight_layout();plt.show()''')
md('''### Queen’s Tower: how much can we discard?
This notebook includes a reduced greyscale copy of the actual module photograph. Rows are observations and columns are features. Use shared grey limits so contrast changes cannot masquerade as better reconstruction. The tiny image is embedded to keep this example portable; the source script below gives the original-size workflow. The storage calculation counts means, left and right vectors, and singular values, not compressed file bytes.''')
im=Image.open(next(L.glob('*_09/queen_bw.png'))).convert('L');im.thumbnail((120,180));buf=io.BytesIO();im.save(buf,format='JPEG',quality=76);image=base64.b64encode(buf.getvalue()).decode()
py('''def tower_demo(encoded):
    tower=np.asarray(Image.open(io.BytesIO(base64.b64decode(encoded))),float)/255
    fac=pca_svd(tower); h,w=tower.shape
    fig,axes=plt.subplots(1,4,figsize=(11,4))
    for ax,rank in zip(axes,[None,1,5,20]):
        pic=tower if rank is None else rebuild(fac,rank)
        ax.imshow(pic,cmap='gray',vmin=0,vmax=1);ax.axis('off')
        ax.set_title('Original preview' if rank is None else f'Rank {rank}')
        if rank:
            print(rank,'· fraction of scalar count',round((w+rank*(1+h+w))/(h*w),3),
                  '· MSE',round(np.mean((tower-pic)**2),6))
    plt.tight_layout();plt.show()''')
md('''The next cell contains the thumbnail and its call. For the study-guide calculation with 600 × 400 pixels and rank 20, compare 400 + 20(600+400+1) numbers with 240,000 pixels. A smaller image requires a larger fraction for the same rank.''')
py('tower_demo('+repr(image)+')');cells[-1].metadata['jupyter']={'source_hidden':True}
md('''The first few components recover broad changes in brightness. Higher ranks restore edges and architectural detail. Because each new singular component is orthogonal to those already included, the squared reconstruction error cannot increase as rank grows. Check that direction against the printed MSEs.''')
for f,desc in [('pca.py','Centred reduced SVD and reconstruction. The returned mean is added only after rebuilding the centred rows.'),('Gaussian.py','Generation, sample centring and arrow scaling. The sample covariance is not exactly the population covariance.'),('svd.py','Track twelve points by index. Replace the undefined plot arguments as explained above before using the standalone file.'),('image.py','Colour conversion, clipping and progressive ranks. The original file expects queen_bw.png and pca.py in its working directory.')]:source(next(L.glob('*_09/'+f)),desc)
