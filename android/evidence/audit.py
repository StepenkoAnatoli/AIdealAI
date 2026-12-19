"""Build a private evaluation in build/. No benchmark texts go into the APK or Git."""
import json, csv, sys, base64
from pathlib import Path
from collections import Counter
import pyarrow.parquet as pq
root=Path(sys.argv[1])
def get(name):
    return json.loads((root/name).read_text())
def b64(s):
    return base64.b64encode(s.encode()).decode()
def rows(name):
    return pq.read_table(root/(name+'.parquet')).to_pylist()
seen=set()
with open('build/audit.tsv','w') as out:
    def add(kind,question):
        if question.strip() in seen:return
        seen.add(question.strip())
        print(kind,b64(question),file=out,sep='\t')
    heq=rows('heq')
    aleph=list(map(json.loads,open(root/'hebench.jsonl')))
    overlap={r['ID'] for r in heq}&{r['id'] for r in aleph}
    print('HeQ and AlephBench',len(heq),len(aleph),'shared IDs',len(overlap))
    for row in heq:add('heq',row['Question'])
    for row in aleph:add('aleph',row['question'])
    for row in get('para.json'):
        add('paraphrase',row['original_text'])
        add('paraphrase',row['paraphrase'])
    gsm=rows('gsm')
    assert all('####' in r['answer'] for r in gsm)
    for row in gsm:add('gsm',row['question'])
    frames=list(csv.DictReader(open(root/'frames.tsv'),delimiter='\t'))
    print('FRAMES references',Counter(sum(bool(v) for k,v in row.items() if k.startswith('wikipedia_link_')) for row in frames))
    for row in frames:add('frames',row['Prompt'])
    # Only inspect the rewrite subset, excluding unrelated SmolTalk components.
    smol=rows('smol')
    for row in smol:
        q=next(m['content'] for m in row['messages'] if m['role']=='user')
        if len(q)<=180:add('rewrite',q)
    print('Distinct routing probes',len(seen))
    for item in get('long.json'):
        turns=[('+' if m.get('has_answer') else '-')+b64(m['content']) for session in item['haystack_sessions'] for m in session if m['role']=='user']
        print('memory',b64(item['question']),*turns,sep='\t',file=out)
