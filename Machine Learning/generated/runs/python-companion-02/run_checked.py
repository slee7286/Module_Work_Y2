"""Re-execute the notebook in a disposable network namespace. Never execute source materials."""
import ast
import os
from pathlib import Path
import socket
import sys
import tempfile
import subprocess
import nbformat as nb
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
NAME = 'Machine_Learning_Python.ipynb'
DESCRIPTIONS = {
'ml-010': 'Signal with Gaussian noise, then two clouds with covariance zero and 0.9. The second cloud tilts upwards.',
'ml-055': 'Histogram of 50 uniform draws and two overlapping normal histograms, one obtained by the inverse CDF.',
'ml-057': 'The sample mean and positive-part James–Stein risks coincide in two dimensions. In five, shrinkage helps most near zero.',
'ml-072': 'Two nearest-neighbour decision maps with the generating boundary shown as a dashed curve. The larger neighbourhood smooths the fit.',
'ml-ps3-grid': 'The PS3 customer sample with decision maps for one, five and the selected number of neighbours. Validation errors vary across noise levels and fold splits. The expected count of nearby points falls rapidly with dimension.',
'ml-114': 'Iterates approaching or oscillating around two. The path for a step size of 2.05 moves away from the minimum.',
'ml-ps4-compare': 'The derivative crosses zero at the minimum of the quadratic. On the regression sample gradient descent approaches the least-squares loss over many steps, whereas Newton reaches it in one update.',
'ml-116': 'Training mean squared error over epochs for different batch sizes, against the least squares benchmark on a log scale.',
'ml-135': 'Training and validation losses for 31 and 300 observations. Vertical lines mark the best validation steps.',
'ml-145': 'Polynomial fits on 30 and ten noisy sine observations. Higher degrees can oscillate far outside the plotted range.',
'ml-147': 'Bias squared, variance, pointwise error, cross-validation and corrected losses by degree. High-degree fits can have very large variance.',
'ml-164': 'Coverage of the true coefficient two as the control effect varies. Model selection can push coverage below the nominal 95 percent.',
'ml-177': 'The sigmoid and tanh curves flatten at extreme inputs. ReLU stays at zero for negative inputs and rises linearly for positive ones.',
'ml-207': 'Principal directions on a Gaussian point cloud and the unit circle transformed into ellipses by scaling and rotation.',
'ml-tower-demo': 'The full Queen’s Tower photograph and six PCA reconstructions. Edges sharpen and pixel error falls as the retained rank rises from one to 200.',
'ml-221': 'Exploration regret rises as commitment regret falls. The total is smallest at 14 trials per arm.',
'ml-223': 'Expected regret against reward gap for fixed exploration lengths, the best gap-specific choice and two UCB algorithms.'}


def execute():
    assert [name for _,name in socket.if_nameindex()]==['lo']
    n=nb.read(NAME,4)
    nb.validate(n)
    for c in n.cells:
        if c.cell_type!='code':continue
        for node in ast.walk(ast.parse(c.source)):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
                assert node.func.id not in {'open','exec','eval','input','__import__','compile'}
    cli=NotebookClient(n,timeout=140,kernel_name='python3',record_timing=False,allow_errors=False)
    cli.execute(cwd=os.getcwd())
    seen=[]
    for c in n.cells:
        for out in c.get('outputs',[]):
            assert out.get('name')!='stderr', (c.id,out.get('text','')[:600])
            if 'image/png' in out.get('data',{}):
                out.metadata['image/png']={'alt': DESCRIPTIONS[c.id]}
                seen.append(c.id)
    assert seen==list(DESCRIPTIONS),seen
    nb.validate(n)
    nb.write(n,NAME)
    print('Kernel complete: loopback only,',len(seen),'figures,',sum(c.cell_type=='code' for c in n.cells),'code cells')


def launch():
    v=Path(sys.prefix)
    # The venv executable uses uv's minor-version alias, alongside its resolved prefix.
    uv=Path(sys.base_prefix).parent
    with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as scratch:
        scratch=Path(scratch)
        source=HERE/NAME
        (scratch/NAME).write_bytes(source.read_bytes())
        opts=['prlimit','--cpu=200','--as=8589934592','--','bwrap','--unshare-net','--die-with-parent','--clearenv',
              '--ro-bind','/usr','/usr','--ro-bind','/etc','/etc','--symlink','usr/bin','/bin',
              '--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--dev','/dev','--proc','/proc',
              '--ro-bind',str(uv),str(uv),'--ro-bind',str(v),str(v),'--ro-bind',str(Path(__file__).resolve()),'/run_checked.py',
              '--bind',str(scratch),'/work','--chdir','/work']
        for k,val in {'HOME':'/work','TMPDIR':'/work','PATH':str(v/'bin')+':/usr/bin:/bin','LANG':'C.UTF-8',
                      'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONNOUSERSITE':'1',
                      'MPLBACKEND':'module://matplotlib_inline.backend_inline','PYTHONDONTWRITEBYTECODE':'1'}.items():
            opts.extend(['--setenv',k,val])
        subprocess.run(opts+[str(v/'bin/python'),'/run_checked.py','inside'],check=True,timeout=250)
        checked=nb.read(scratch/NAME,4)
        assert [(c.id,c.source) for c in checked.cells]==[(c.id,c.source) for c in nb.read(source,4).cells]
        nb.validate(checked)
        nb.write(checked,source)

if __name__=='__main__':
    if sys.argv[1:]==['inside']: execute()
    else: launch()
