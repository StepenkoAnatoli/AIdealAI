"""Score deployed quantized weights on two sets with identical teacher prompts."""
from pathlib import Path
import numpy as np, os
from fit import nll,read

from prior import deployed

def evaluate(which,indices,batch):
    ids,a,b,strength=deployed(which)
    assert np.isin(ids,indices).all()
    full=np.zeros((len(indices),8),'f')
    full[np.searchsorted(indices,ids)]=b
    return nll(batch,a,full,strength)

for split in ['test','hebrew','reason','talk','external']:
    ids,batch,lengths=read(split)
    frozen=-batch[-1]
    prev=evaluate('build/'+os.environ.get('PRIOR','v6.java'),ids,batch)
    curr=evaluate('src/TrialWeights.java' if os.environ.get('RUN')=='8' else 'src/ChatWeights.java',ids,batch)
    cuts=np.cumsum([0]+lengths[:-1])
    print(split,'perplexities',*[float(np.exp(x.mean())) for x in [frozen,prev,curr]])
    print('Improved vs previous',sum(np.add.reduceat(curr-prev,cuts)<0))
    with open('dialogue/'+split+os.environ.get('RUN','7')+'.csv','w') as out:
        print('id,tokens,base,previous,current',file=out)
        for i,(start,n) in enumerate(zip(cuts,lengths)):
            print(i+1,n,*[round(float(x[start:start+n].sum()),6) for x in [frozen,prev,curr]],sep=',',file=out)
