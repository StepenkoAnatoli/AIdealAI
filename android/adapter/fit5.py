"""Fit the two World residuals on train5 only. Run from android/."""
import base64
import gzip
import io
from pathlib import Path
import re
import struct
import numpy as np

def features(text):
    for word in set(re.findall('[a-z]+', text.lower())):
        yield word
        w = '^'+word+'$'
        for n in range(3, 6):
            for i in range(len(w)-n+1):
                yield '#'+w[i:i+n]

rows = [line.split('\t', 1) for line in Path('adapter/train5.tsv').read_text().splitlines()]
target = np.eye(8)[[int(y) for y, _ in rows]]
words = {word:i for i, word in enumerate(sorted({k for _, t in rows for k in features(t)}))}
f = np.zeros((len(rows), len(words)))
for i, (_, text) in enumerate(rows):
    for word in features(text):
        f[i, words[word]] = 1 if word.startswith('#') else 3
f /= np.linalg.norm(f, axis=1, keepdims=True)
coeff = f.T @ np.linalg.solve(f@f.T+.12*np.eye(len(rows)), target-.125)

data = np.fromfile('build/train5.bin', '>f4').reshape(len(rows),1032).astype('f8')
mean = data[:,8:].mean(0)
scale = data[:,8:].std(0).clip(min=.15)
x = np.column_stack([(data[:,8:]-mean)/scale, np.ones(len(rows))])
a = np.random.default_rng(505).normal(0, .01, (1025,8))
b = np.zeros((8,8))
m, v = [[np.zeros_like(t) for t in [a,b]] for _ in range(2)]
for step in range(1,301):
    z = x@a
    logits = data[:,:8]+z@b
    prob = np.exp(logits-logits.max(1, keepdims=True))
    d = (prob/prob.sum(1,keepdims=True)-target)/len(rows)
    for i,(w,g) in enumerate([(a,x.T@(d@b.T)),(b,z.T@d)]):
        g += .001*w
        m[i] = .9*m[i]+.1*g
        v[i] = .999*v[i]+.001*g*g
        w -= .009*m[i]/(1-.9**step)/(np.sqrt(v[i]/(1-.999**step))+1e-8)
a[:-1] /= scale[:,None]
a[-1] -= mean@a[:-1]

scale = np.abs(coeff).max()/127
raw = io.BytesIO()
raw.write(a.astype('>f4').tobytes()+b.astype('>f4').tobytes()+struct.pack('>if',len(words),scale))
for key in words:
    raw.write(struct.pack('>H',len(key))+key.encode()+np.rint(coeff[words[key]]/scale).astype('i1').tobytes())
encoded = base64.b64encode(gzip.compress(raw.getvalue(), mtime=0)).decode()
chunks = [' +\n'.join('        "'+part[j:j+108]+'"' for j in range(0,len(part),108))
          for part in [encoded[i:i+36000] for i in range(0,len(encoded),36000)]]
Path('src/GoalWeights.java').write_text('package io.github.stepenkoanatoli.aidealai;\nfinal class GoalWeights {\n    static final String[] DATA={\n'+',\n'.join(chunks)+'\n    };\n}\n')
