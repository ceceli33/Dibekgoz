"""Yalnız dış ortam. Gözlemler tek duyulu, kurala ilişkin bilgi öğrenciye gitmez."""
from ana42 import *
def train(b,seed,kind,n=40960):
    if kind==0:return ortam.training(b,seed,n)
    r=np.random.default_rng(seed)
    p=ortam.ters(r,ortam.ACIK[r.random((n,len(ortam.ACIK))).argsort(1)[:,:6]])
    # Değişme ve tekil bozulma olasılıklarını her akış için yeniden çek.
    lengths=r.integers(1,6,n)
    rate=r.uniform(.01,.28 if kind==1 else .5,(n,1))
    noise=r.uniform(0,.11 if kind==1 else .035,(n,1))
    s=r.integers(0,2,(n,1))
    changes=(r.random((n,5))<rate).cumsum(1)
    state=(s+np.c_[np.zeros(n,int),changes])%2
    display=(state[:,:5]+(r.random((n,5))<noise))%2
    # Blokların her birinde sonraki olayın duyusal karşılığı gözlemlenir.
    obs=ortam.islem(p,np.c_[display,state[:,-1]])
    frames=np.concatenate((p,obs[...,None]),axis=-1).reshape(n,18)
    mid=r.integers(2,size=(n,1));ids=r.integers(b.shape[2],size=frames.shape)
    x=b[mid,frames-1,ids]
    x[:,:15]*=(np.arange(15)[None,:]>=15-3*lengths[:,None])[...,None]
    return x[:,:17].copy(),x[:,17].copy()
