"""REV8. Gözlem ortamı, duruş, gelecek denetimi ve bağımsız puanlayıcı."""
from banka8 import np,prev,o,ROOT
from algila8 import _attention,_unit

_H=7
_COST=.015


def _scene(r,clean,rate):
    shape=(len(clean),9)
    wrong=r.random(shape)<rate[:,None]
    return (clean[:,None]+wrong*r.integers(1,16,shape))%16


def film(r,n,st):
    """Eğitim. Her sahnede hata olasılığı bir kez örneklenir."""
    shown=_scene(r,r.integers(16,size=n),r.uniform(0.,.5,size=n))
    return shown*st+r.integers(st,size=shown.shape)


def _live(A,h,idx):
    """Yalnız aktif satırlardaki açık çekimleri A'ya ilet."""
    n=len(idx)
    counts=np.zeros(n,np.int32)
    pred=np.empty((n,32),'f')
    risk=np.empty(n,'f')
    active=np.arange(n)
    for t in range(1,_H+1):
        if not len(active):break
        p,loss,again=A.read(h[idx[active,:t]])
        assert np.isfinite(p).all() and np.isfinite(loss).all() and again.dtype==np.bool_
        stop=~again if t<_H else np.ones(len(active),bool)
        done=active[stop]
        counts[done]=t
        pred[done]=p[stop]
        risk[done]=loss[stop]
        active=active[~stop]
    assert not len(active) and counts.min()>=1
    return counts,pred,risk


def _checked(A,h,idx):
    res=_live(A,h,idx)
    hidden=np.arange(idx.shape[1])>=res[0][:,None]
    masked=np.where(hidden,(idx+149)%len(h),idx)
    repeat=_live(A,h,masked)
    for a,b in zip(res,repeat):assert np.array_equal(a,b)
    return res


def _read_A(A,net,h,idx,n):
    t=int(n.max())
    valid=np.arange(t)<n[:,:,None]
    mem=np.zeros((*valid.shape,32),'f')
    mem[valid]=h[idx[:,:,:t][valid]]
    w=np.zeros(valid.shape,'f')
    for q in range(1,t+1):
        m=n==q
        if m.any():
            w[m,:q]=_attention(_unit(mem[m][:,:q]),A.att)[1]
    assert (w[~valid]==0).all() and np.allclose(w.sum(2),1)
    return prev.answer(net,mem,w)

def _old(i):
    net=o.model(i,'W')
    with np.load(ROOT/'b3/sonuc'/f'{i:02}'/'W.npz',allow_pickle=False) as f:
        weights=f['w']
        p=0
        for a in net.W:
            a[:]=weights[p:p+a.size].reshape(a.shape)
            p+=a.size
            a.setflags(write=False)
        assert p==len(weights)
    V=prev.old.restore(i,ROOT/'b5/kayit')[0]
    return net,V
