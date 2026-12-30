"""Özellikler yalnız sabit 28 baytlık dizilerden hesaplanır."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np,sys
import gozoz,sesoz,gorsel,ses4,doku4,tini4
def bir(arg):
    k,m,i=arg
    with np.load('veri/b%d.npz'%k) as z:x=z['va'[m]]
    if m==0:
        import vision42
        return (gozoz.features,doku4.features,vision42.features)[i](gorsel.map32(x))
    import audio42
    return (sesoz.features,tini4.features,audio42.features)[i](ses4.unpack(x))
def yap(k):
    with ProcessPoolExecutor(6) as pool:
        a=list(pool.map(bir,[(k,m,i) for m in range(2) for i in range(3)]))
    assert all(np.isfinite(t).all() for t in a)
    print(k,[t.shape for t in a],flush=True)
    np.savez('ara/f%d.npz'%k,x=np.hstack(a[:3]),y=np.hstack(a[3:]))
if __name__=='__main__':
    for k in sys.argv[1:]:yap(int(k))
