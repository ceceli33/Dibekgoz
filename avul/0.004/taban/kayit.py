import numpy as np, json,hashlib
from pathlib import Path
def h(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def rec(i,t,**data):
    dest=Path('tur/%02d.json'%i)
    if i>1:assert Path('tur/%02d.json'%(i-1)).exists()
    msg=dict(tur=i,adi=t,bulgu=data)
    raw=json.dumps(msg,ensure_ascii=False,indent=2,default=lambda v:v.tolist(),allow_nan=False)
    if dest.exists():assert dest.read_text()==raw,('tekrar farklı',i)
    else:dest.write_text(raw)
    print(i,t,flush=True)
def bank(k):return np.load('veri/b%d.npz'%k)
def denetle(K):
    out={}
    for m in 'va':
        seen=set();c=[]
        for k in K:
            a=bank(k)[m]
            now={hashlib.sha256(row.tobytes()).digest() for row in a}
            assert not seen.intersection(now),('çakışma',m,k)
            c.append([len(a),len(now)])
            seen.update(now)
        out[m]=c
    return out
bar=np.array([90,90,90,90,80,80,85,80,85,80])
