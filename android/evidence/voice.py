"""Local speech integration check. No audio is persisted by the app."""
import subprocess
import csv, io, json, re, tarfile, wave, sys, urllib.request as http
from pathlib import Path
root=Path(sys.argv[1])
def words(msg):return re.findall('[א-תa-z0-9]+',msg.lower())
def errors(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a):
        nxt=[i+1]
        for j,y in enumerate(b):nxt.append(min(prev[j]+(x!=y),prev[j+1]+1,nxt[-1]+1))
        prev=nxt
    return prev[-1]
rows=list(csv.reader(open(root/'fleurs.tsv'),delimiter='\t'))
refs={r[1]:words(r[3]) for r in rows}
total=wrong=seen=0
with tarfile.open(root/'fleurs.tgz','r|gz') as t:
    for f in t:
        k=f.name.split('/')[-1]
        if k not in refs:continue
        src=wave.open(io.BytesIO(subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i','pipe:0','-ar','16000','-ac','1','-f','wav','pipe:1'],input=t.extractfile(f).read())))
        assert src.getframerate()==16000 and src.getnchannels()==1 and src.getsampwidth()==2
        audio=io.BytesIO()
        with wave.open(audio,'wb') as dest:
            dest.setnchannels(1);dest.setsampwidth(2);dest.setframerate(16000);dest.writeframes(src.readframes(src.getnframes()))
        req=http.Request('http://127.0.0.1:8787/transcribe?lang=he',data=audio.getvalue(),headers={'Content-Type':'audio/wav'})
        try: hypothesis=words(http.urlopen(req,timeout=90).read().decode())
        except http.HTTPError as e:
            if e.code!=422:raise
            hypothesis=[]
        total+=len(refs[k]);wrong+=errors(refs[k],hypothesis);seen+=1
        print(k,seen,wrong,total,round(wrong/total,3),flush=True)
        if seen==10:break
