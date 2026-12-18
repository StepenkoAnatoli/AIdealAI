"""Materialize a frozen external evaluation only, from OASST1. No training."""
import gzip, hashlib, json, sys
from pathlib import Path
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='286a6e9a5a413b3272ae9c0b5a20d327983dea1c24342ae28cb244a6da65185c'
pairs=Path('dialogue/external.ids').read_text().splitlines()
ids={i for x in pairs for i in x.split()}
data={}
for line in gzip.open(src):
    row=json.loads(line)
    if row['message_id'] in ids:
        data[row['message_id']]=' '.join(row['text'].split())
training={r.rsplit('\\t',1)[0].lower() for r in (Path('build/train6.tsv').read_text()+Path('build/train7.tsv').read_text()).splitlines()}
assert all(data[i.split()[0]].lower() not in training for i in pairs)
with open('build/external.tsv','w') as f:
    for pair in pairs:
        print(*(data[i] for i in pair.split()),sep='\t',file=f)
