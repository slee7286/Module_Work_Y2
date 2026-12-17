from time import perf_counter_ns
from pathlib import Path
import csv

def tree(k):
    if not k: return 0
    if k == 1: return 1
    return tree(k-2) + tree(k-1)

def table(k):
    seq = [0, 1]
    for i in range(2, k+1):
        seq.append(seq[i-1]+seq[i-2])
    return seq[k]

def benchmark(fn, k, count):
    start = perf_counter_ns()
    for _ in range(count):
        result = fn(k)
    return result, (perf_counter_ns()-start) / 1e9 / count

assert tree(0) == table(0) == 0
assert tree(10) == table(10) == 55
with Path('review/timings.csv').open('w') as handle:
    out=csv.writer(handle);out.writerow(['n','F(n)','tree_reps','tree_s','table_reps','table_s','ratio','tree_adds','table_adds'])
    for n in range(1,41):
        r=max(1, 25000//table(n+1))
        a, x=benchmark(tree,n,r)
        b, y=benchmark(table,n,5000)
        assert a == b
        out.writerow([n,a,r,x,5000,y,x/y,table(n+1)-1,n-1])
        if n%10==0:print(n,a,r,x,y,x/y,table(n+1)-1,n-1)
