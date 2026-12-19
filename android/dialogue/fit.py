"""Train a rank-eight chat residual over frozen Qwen3 logits, then evaluate it."""
import base64, os
from pathlib import Path
import numpy as np

def read(split):
    rows=[]
    with open('build/chat-'+split+'.bin','rb') as f:
        count=int.from_bytes(f.read(4),'big')
        ids=np.fromfile(f,'>i4',count)
        while size:=f.read(4):
            n=int.from_bytes(size,'big')
            assert 1<=n<=64
            rows.append(np.fromfile(f,'>f4',n*(1026+count)).reshape(n,-1))
    lengths=[len(r) for r in rows]
    assert len(lengths)==len(Path(('build/' if split in ['train8','train6','external','train7','dev7'] else 'dialogue/')+split+'.tsv').read_text().splitlines())
    data=np.vstack(rows).astype('f')
    assert np.isfinite(data).all()
    print(split,'replies',len(rows),'tokens',len(data),'base NLL',-data[:,1].mean())
    index={x:i for i,x in enumerate(ids)}
    y=np.array([index.get(int(t),-1) for t in data[:,0]])
    h=np.column_stack([data[:,2:1026],np.ones(len(y),'f')])
    return ids,(y,h,np.exp(data[:,1026:]),data[:,1]),lengths

def nll(batch,a,b,strength):
    # All non-updated logits retain their original mass.
    y,h,p,logp=batch
    delta=np.clip((h@a)@b.T,-2,2)*strength
    correction=np.log1p((p*np.expm1(delta)).sum(1))
    return correction-logp-np.where(y<0,0,delta[np.arange(len(y)),y])

def quantize(x):
    scale=np.max(np.abs(x),axis=0).clip(min=1e-8)/127
    z=np.rint(x/scale).clip(-127,127).astype('i1')
    return scale.astype('>f4').tobytes()+z.tobytes(),z*scale

def fit(ids,train,dev):
    y,h,p,_=train
    assert (y>=0).all()
    mean=h[:,:-1].mean(0)
    scale=h[:,:-1].std(0).clip(min=.5)
    x=h.copy()
    x[:,:-1]=(x[:,:-1]-mean)/scale
    rng=np.random.default_rng(505)
    from prior import deployed
    prior,a,old,strength=deployed('build/'+os.environ.get('PRIOR','v6.java'))
    assert strength==1.0 and np.isin(prior,ids).all()
    a=a.copy()
    a[-1]+=mean@a[:-1]
    a[:-1]*=scale[:,None]
    b=np.zeros((p.shape[1],8),'f')
    b[np.searchsorted(ids,prior)]=old
    origin=[a.copy(),b.copy()]
    m,v=[[np.zeros_like(t) for t in [a,b]] for _ in range(2)]
    best=np.inf
    trial=os.environ.get("RUN")=="8"
    for step in range(1,301):
        # Preserve broad original tasks alongside structured follow-ups.
        if trial:
            if (step-1)%8==0: batches=np.array_split(rng.permutation(len(x)),8)
            j=batches[(step-1)%8]
        else:
            j=rng.choice(len(x),192,replace=False)
        z=x[j]@a
        d=z@b.T
        mass=p[j]*np.exp(d.clip(-2,2))
        grad=mass/(1+(mass-p[j]).sum(1,keepdims=True))
        grad[np.arange(len(j)),y[j]]-=1
        grad=(grad*(abs(d)<2)+.0005*d)/len(j)
        for i,(w,g) in enumerate([(a,x[j].T@(grad@b)),(b,grad.T@z)]):
            g+=.001*(w-origin[i])
            m[i]=.9*m[i]+.1*g
            v[i]=.999*v[i]+.001*g*g
            rate=(.00025 if i==0 else .001) if trial else .0015
            w-=rate*(m[i]/(1-.9**step))/(np.sqrt(v[i]/(1-.999**step))+1e-8)
        if step%(8 if trial else 10)==0:
            raw=a.copy()
            raw[:-1]/=scale[:,None]
            raw[-1]-=mean@raw[:-1]
            ba,qa=quantize(raw)
            bb,qb=quantize(b)
            for strength in [.25,.5,.75,1.]:
                loss=nll(dev,qa,qb,strength).mean()
                if loss<best:
                    best=loss
                    result=step,strength,ba+bb,qa,qb
    return result

def emit(ids,strength,packed):
    raw=len(ids).to_bytes(4,'big')+ids.astype('>i4').tobytes()+packed
    text=base64.b64encode(raw).decode()
    src=Path('dialogue/weights.template').read_text()
    name='TrialWeights' if os.environ.get('RUN')=='8' else 'ChatWeights'
    Path('src/'+name+'.java').write_text(src.replace('class ChatWeights','class '+name).replace('STRENGTH',str(strength)).replace('PACKED',
        ' +\n'.join('        "'+text[i:i+108]+'"' for i in range(0,len(text),108))))

if __name__=='__main__':
    ids,train,_=read(os.environ.get('TRAIN','train7'))
    subset,dev,_=read('dev7')
    assert np.array_equal(ids,subset)
    step,strength,packed,a,b=fit(ids,train,dev)
    print('step',step,'strength',strength,'NLL train',nll(train,a,b,strength).mean(),'dev',nll(dev,a,b,strength).mean())
    emit(ids,strength,packed)
