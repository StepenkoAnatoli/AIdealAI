"""Score deployed quantized weights on two sets with identical teacher prompts."""
from pathlib import Path
import numpy as np, re, base64, io
from fit import nll,read

def deployed(name):
    src=Path(name).read_text()
    strength=float(re.search('SCALE=([0-9.]+)f',src)[1])
    f=io.BytesIO(base64.b64decode(''.join(re.findall('"([0-9a-zA-Z+/=]+)"',src))))
    n=int.from_bytes(f.read(4),'big')
    ids=np.frombuffer(f.read(4*n),'>i4')
    def block(rows):
        scale=np.frombuffer(f.read(32),'>f4')
        return np.frombuffer(f.read(8*rows),'i1').reshape(rows,8)*scale
    return ids,block(1025),block(n),strength

def evaluate(which,indices,batch):
    ids,a,b,strength=deployed(which)
    assert np.isin(ids,indices).all()
    full=np.zeros((len(indices),8),'f')
    full[np.searchsorted(indices,ids)]=b
    return nll(batch,a,full,strength)

for split in ['test','external']:
    ids,batch,lengths=read(split)
    frozen=-batch[-1]
    prev=evaluate('build/v5.java',ids,batch)
    curr=evaluate('src/ChatWeights.java',ids,batch)
    cuts=np.cumsum([0]+lengths[:-1])
    print(split,'perplexities',*[float(np.exp(x.mean())) for x in [frozen,prev,curr]])
    print('Improved vs previous',sum(np.add.reduceat(curr-prev,cuts)<0))
    with open('dialogue/'+split+'6.csv','w') as out:
        print('id,tokens,base,previous,current',file=out)
        for i,(start,n) in enumerate(zip(cuts,lengths)):
            print(i+1,n,*[round(float(x[start:start+n].sum()),6) for x in [frozen,prev,curr]],sep=',',file=out)
