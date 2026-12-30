from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np,sys,hashlib
import resim,gorsel,dalga,ses4,gozoz,sesoz
def tek(args):
    k,n,i,m=args
    s=145800000+k*1000000+2*(n*10000+i)
    im=resim.draw(n,s,m)
    w=dalga.draw(n,s+1,m)
    return gorsel.packets(im),ses4.packets(w)
def build(k):
    size=192 if k==0 else 64
    args=[(k,n,i, (i%2 if k==0 else (k-1)%2)) for n in range(1,13) for i in range(size)]
    with ProcessPoolExecutor(5) as pool:
        v,a=map(np.stack,zip(*pool.map(tek,args,chunksize=12)))
    assert v.shape==(size*12,85,28) and a.shape==(size*12,33,28)
    assert (v[:,:,12:]==136).all() and (a[:,:,:12]==136).all()
    x=gozoz.features(gorsel.map32(v));y=sesoz.features(ses4.unpack(a))
    assert np.isfinite(x).all() and np.isfinite(y).all()
    np.savez('veri/b%d.npz'%k,x=x,y=y,v=v,a=a)
    print(k,v.shape,a.shape,x.shape,y.shape,hashlib.sha256(v.tobytes()+a.tobytes()).hexdigest(),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:build(int(k))
