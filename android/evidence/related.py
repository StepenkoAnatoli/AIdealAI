"""Run E5 on the workstation and export lesson IDs only. No model download on Android."""
import sys, json, subprocess as sp
from pathlib import Path
import numpy as np
import tokenizers, onnxruntime as ort
from collections import defaultdict
base=Path(sys.argv[1])
rows=json.loads(sp.check_output(['node','-e',"const l=require('../knowledge/tool.cjs');console.log(JSON.stringify(l.corpus(l.load())))"]))
docs=defaultdict(list)
for r in rows:
    docs[r['id'].split('#')[0]].append(r['lesson']+' '+r['section'])
keys=list(docs)
questions=json.load(open('../search/questions.json'))['questions']
opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
model=ort.InferenceSession(str(base/'e5.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
tok=tokenizers.Tokenizer.from_file(str(base/'tokenizer.json'));tok.enable_padding(pad_id=1,pad_token='<pad>');tok.enable_truncation(max_length=128)
def embed(lines):
    vec=[]
    for i in range(0,len(lines),8):
        items=tok.encode_batch(lines[i:i+8])
        mask=np.array([x.attention_mask for x in items],dtype='int64')
        feed=dict(input_ids=np.array([x.ids for x in items],dtype='int64'),attention_mask=mask,token_type_ids=np.zeros_like(mask))
        out=model.run(None,{a.name:feed[a.name] for a in model.get_inputs()})[0]
        vec.extend((out*mask[:,:,None]).sum(1))
    x=np.array(vec)
    return x/np.linalg.norm(x,axis=1,keepdims=True)
d=embed(['passage: '+'; '.join(x) for x in docs.values()])
q=embed(['query: '+r['q'] for r in questions])
hits=[]
for r,ids in zip(questions,(-q@d.T).argsort(1)):
    hits.append(next((rank for rank,i in enumerate(ids) if any(keys[i].endswith('/'+a) or keys[i]==a for a in r['lessons'])),999))
print('E5 titles first/top3 of',len(hits),sum(i==0 for i in hits),sum(i<3 for i in hits))
near={k:[keys[j] for j in ids if keys[j]!=k][:2] for k,ids in zip(keys,(-d@d.T).argsort(1))}
Path('evidence/related.json').write_text(json.dumps(near,indent=1)+'\n')
