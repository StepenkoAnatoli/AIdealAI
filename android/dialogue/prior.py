from pathlib import Path
import numpy as np, re, base64, io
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

