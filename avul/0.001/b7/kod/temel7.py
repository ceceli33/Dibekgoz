"""REV7'nin REV9/10 tarafından kullanılan bağımsız dört kayıt seçicisi.
Kendi oluşturucusu ve kendi örnek üreticisi ayrı tohumlarla başlar.
REV6'ya ve REV7'nin görsel başlıklarına ait hiçbir parametreye başvurmaz.
"""
import sys
from types import SimpleNamespace
from banka7 import o,np,ROOT
from kalici7 import LongMemory

sys.path.insert(0,str(ROOT/'b5/kod'))
import bir as rev
from ogrenci5 import unit,answer,MLP
old=rev.akim
rev.install()

def trials(r,b,styles,dual,train=False):
    # Tek ipucu veya 2 x 2 kombinasyon. Eşlemeler her bölümde bağımsız.
    ids=r.random((b,16)).argsort(1)
    cue=ids[:,:4]
    vals=ids[:,4:8]
    g=np.column_stack([np.tile(np.arange(4),(b,1)),r.integers(4,size=(b,8))])
    g=np.take_along_axis(g,r.random(g.shape).argsort(1),1)
    rows=np.arange(b)[:,None]
    rate=r.uniform(.1,.35,(b,1))
    errors=r.random((b,12))<rate
    link=(g+errors*r.integers(1,4,g.shape))%4
    x=cue[rows,g//2 if dual else g]*styles+r.integers(styles,size=g.shape)
    y=vals[rows,link]*styles+r.integers(styles,size=g.shape)
    context=cue[rows,2+g%2]*styles+r.integers(styles,size=g.shape) if dual else None
    # Soru ve cevaplar ayrı sırada. Aynı tekil ipucu iki bağlamda da birebir aynı.
    group=r.integers(4,size=(b,4)) if train else r.random((b,4)).argsort(1)
    opt=r.random((b,4)).argsort(1)
    st=cue*styles+r.integers(styles,size=(b,4))
    query=st[rows,group//2 if dual else group]
    ctxq=st[rows,2+group%2] if dual else None
    # Sonradan gelen duyum da geçmişle aynı bozulma sürecinden geçer.
    new=(group+(r.random(group.shape)<rate)*r.integers(1,4,group.shape))%4
    z=vals[rows,new]*styles+r.integers(styles,size=group.shape)
    probes=vals[rows,opt]*styles+r.integers(styles,size=group.shape)
    target=opt.argsort(1)[rows,group]
    conflict=((g[:,None]==group[:,:,None])&errors[:,None]).any(-1)
    return x,y,context,query,ctxq,z,probes,target,conflict
def join(h,x,c):return h[x] if c is None else unit(h[x])+unit(h[c])
def memory(i):return LongMemory(21200000+i)

def train(i,dst):
    model=memory(i)
    h=o.prepare(i,False)[2]
    rng=np.random.default_rng(21320000+i)
    for step in range(500):
        x,y,c,q,d,z,*_=trials(rng,96,1024,bool(step%2),train=True)
        loss=model.update(join(h,x,c),h[y],join(h,q,d),h[z])
        assert np.isfinite(loss)
    with (dst/f'{i:02}.npz').open('xb') as f:
        np.savez_compressed(f,**{str(j):w for j,w in enumerate(model.parameters())})
    return model

def restore(i,dst):
    model=memory(i)
    with np.load(dst/f'{i:02}.npz',allow_pickle=False) as f:
        for j,w in enumerate(model.parameters()):
            v=f[str(j)]
            assert v.shape==w.shape and v.dtype==w.dtype and np.isfinite(v).all()
            w[...]=v
            w.setflags(write=False)
    return SimpleNamespace(M=model)
