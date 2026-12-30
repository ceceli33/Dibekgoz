"""0.004 üreticisinin aynı uyaranları ve paketleri. Tohum aileleri ayrık."""
import numpy as np,sys,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import banka
def uret(k):
    if k>=3:assert Path('tur/50.json').exists()
    size=384 if k==0 else 64
    # Yeni veri bankası. İlk sürümle aynı üretim rejimi ve aynı duyusal çözünürlük
    args=[(k+31,n,i,(i%2 if k==0 else (k-1)%2)) for n in range(1,13) for i in range(size)]
    with ProcessPoolExecutor(6) as pool:
        v,a=map(np.stack,zip(*pool.map(banka.tek,args,chunksize=16)))
    assert v.shape==(12*size,85,28) and a.shape==(12*size,33,28)
    assert (a[:,:,:12]==136).all() and (v[:,:,12:]==136).all()
    np.savez('veri/b%d.npz'%k,v=v,a=a)
    print(k,len(a),hashlib.sha256(v.tobytes()+a.tobytes()).hexdigest(),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:uret(int(k))
