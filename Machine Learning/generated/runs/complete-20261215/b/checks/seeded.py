"""Independent B4 calculation, using block sums and a priority queue. Neither Python listing is run."""
from math import sqrt,log,fsum
from random import Random
from itertools import islice

def mt(seed):
    """Reconstruct the legacy single-seed MT19937 state in the standard library, not NumPy."""
    state=[seed]
    for j in range(1,624):
        prev=state[-1];state.append((1812433253*(prev^(prev>>30))+j)&0xffffffff)
    r=Random(0);r.setstate((3,tuple(state)+(624,),None));return r

def normals(r):
    """Polar transform; order of each pair matters for the reconstruction."""
    while True:
        a,b=2*r.random()-1,2*r.random()-1
        r2=a*a+b*b
        if 0<r2<1:
            c=sqrt(-2*log(r2)/r2);yield b*c;yield a*c
from pathlib import Path
from heapq import heapify,heapreplace
from statistics import NormalDist
from collections import Counter
import json
z=NormalDist().inv_cdf(.975);errors=normals(mt(1));counts=Counter();freq=Counter()
for trial in range(1000):
    noise=list(islice(errors,300));initial=[fsum(noise[j:240:30]) for j in range(30)]
    for gap in (0,3):
        # Keep only (negative mean, arm, draw count, noise sum). Arm mean cancels in coverage test.
        heap=[(-j*gap-S/8,j,8,S) for j,S in enumerate(initial)];heapify(heap)
        for x in noise[240:]:
            _,j,k,S=heap[0];k+=1;S+=x;heapreplace(heap,(-j*gap-S/k,j,k,S))
        _,j,k,S=heap[0];counts[gap]+=int(abs(S)<=z*sqrt(k));freq[gap,j]+=1
        if gap:assert j==29 and k==68
assert counts=={0:797,3:952} and sum(freq[0,i] for i in range(30))==1000
res=dict(method='stdlib MT19937 state and polar normal pairs; 8 round-robin block sums per arm followed by 60 heap replacements; test absolute standardized noise sum at winning index',trials=1000,T=300,K=30,z=z,cover_count_by_gap=counts,winning_indexes_by_gap={g:[freq[g,i] for i in range(30)] for g in [3,0]},max_fixed_8_pull_chance_above_z=1-.975**30,adjacent_inversion_after_8=NormalDist().cdf(-3/sqrt(2/8)))
print(json.dumps(res));Path(__file__).with_suffix('.json').write_text(json.dumps(res,indent=2)+'\n')
