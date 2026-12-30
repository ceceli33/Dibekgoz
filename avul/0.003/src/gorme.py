from veri import *
import bakis,doku,havuzla,piramit
from functools import lru_cache
@lru_cache(8)
def paket(s):return np.load(C/f'b{s}.npy')
@lru_cache(12)
def goz(s,k):return bakis.ac(paket(s)[:,:,:k].reshape(-1,k,28))
def oz(x,k):
    im=piramit.kat(x,k)
    im=im.repeat(16//im.shape[1],1).repeat(16//im.shape[2],2)
    d=doku.features(im)
    if k==21:
        four=havuzla.features(x)
    else:four=x[:,0]
    import spektrum as serbest
    return [x[:,0],d,four,serbest.features(im)]
def features(s,k):
    path=C/f'f{s}-{k}.npz'
    if not path.exists():
        a=oz(goz(s,k),k)
        assert all(len(u)==len(a[0]) and np.isfinite(u).all() for u in a)
        np.savez(path, *[u.astype('f') for u in a])
    with np.load(path) as f:return [f[n] for n in f.files]
def proj(x,d,white=.75):
    a=x.astype('d')
    mu=a.mean(0)
    a-=mu
    sc=a.std(0).clip(min=.001)
    a/=sc
    v,w=np.linalg.eigh(a.T@a/len(a))
    v=v[-d:];w=w[:,-d:]
    w*=np.where(w[np.abs(w).argmax(0),np.arange(len(v))]<0,-1,1)
    return mu.astype('f'),(w/sc[:,None]/np.maximum(v,1.e-5)[None,:]**(.5*white)).astype('f')
def emb(x,p):return ((x-p[0])@p[1]).clip(-6,6)
def apply(u,cols):return np.column_stack([u[k] for k in cols])
def diag(train,test):
    # Eigendirections and nearest mean are separate diagnostic comparisons only.
    x=train.reshape(24,-1,train.shape[-1])[-8:].astype('d')
    y=test.reshape(-1,len(test[0]))[-384:].astype('d')
    a=x.mean(1)
    b=(x-a[:,None,:]).reshape(-1,len(a[0]))
    cov=b.T@b/len(b)
    w=np.linalg.solve(cov+np.eye(len(cov))*max(np.trace(cov)/len(cov)*.01,1e-10),a.T)
    j=(y@w-.5*(a*w.T).sum(1)).argmax(1)
    return float((j==np.repeat(np.arange(8),48)).mean())
def build(t):
    s,k=t
    return (s,k,[a.shape for a in features(s,k)])
def batch(group):
    with ProcessPoolExecutor(4) as pool:
        for x in pool.map(build,[(s,k) for s in group for k in (1,5,21)]):print(x,flush=True)
def probe():
    d={}
    for k in (1,5,21):
        a,b,c=[features(s,k) for s in [0,1,3]]
        d[k]=[[diag(x,y),diag(x,z)] for x,y,z in zip(a,b,c)]
    evt(4,dict(dogruluk=d,sira=['tam','yerel','ozet','frekans'],aciklama='yalniz dis tani - 8 sinif'))
if __name__=='__main__':batch(range(4));probe()
