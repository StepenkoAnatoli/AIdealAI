"""Paired prompt bootstrap. Conditional on the small chosen set of prompts."""
import numpy as np
import csv
from pathlib import Path
for name in ('test','external','reason','hebrew','talk'):
    with Path('dialogue/'+name+'7.csv').open() as f:
        rows=np.array([[float(x[k]) for k in ['tokens','base','previous','current']] for x in csv.DictReader(f)])
    rng=np.random.default_rng(606)
    sums=rows[rng.integers(0,len(rows),size=(10000,len(rows)))].sum(1)
    for k,ref in [(1,'frozen'),(2,'0.006')]:
        ratio=np.exp((sums[:,3]-sums[:,k])/sums[:,0])
        print(name,ref,'relative perplexity interval',np.percentile(ratio,[2.5,97.5]).round(3))
