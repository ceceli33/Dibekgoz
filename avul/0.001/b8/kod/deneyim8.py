"""REV8 gözlem ortamı ile ayrı eğitim uyaranları."""
from banka8 import np,prev
unit=prev.unit

def episode(r,h,st,b,n,dual,shared,train):
    # Her bölüm için yeni atama. 6 farklı ipucundan en çok altısı, ayrı yanıt havuzu.
    pool=r.random((b,16)).argsort(1)
    keys=pool[:,:6]
    width=max(4,n)
    values=pool[:,6:6+width]
    row=np.arange(b)[:,None]
    count=r.integers(1,n+1,(b,1)) if train else np.full((b,1),(n+1)//2 if shared else n)
    mapping=(r.random((b,n)).argsort(1)%count)
    order=r.random((b,12)).argsort(1)
    g=np.concatenate([np.tile(np.arange(n),(b,1)),r.integers(n,size=(b,12-n))],axis=1)[row,order]
    # 4'te 2×2, 5 ve 6'da 2×3. Ana ipucu ve bağlam havuzları ayrık.
    span=(n+1)//2
    rate=r.uniform(.10,.35,(b,1))
    def heard(a):
        return (mapping[row,a]+(r.random(a.shape)<rate)*r.integers(1,width,a.shape))%width
    t=r.integers(0,n,(b,4)) if train else r.random((b,max(n,4))).argsort(1)[:,:4]%n
    codes=r.integers(st,size=(b,32)) if train else r.random((b,st)).argsort(1)
    def key(groups,s1,s2):
        p=keys[row,groups//span if dual else groups]*st+s1
        if not dual:return p[:,:,None],h[p]
        j=keys[row,2+groups%span]*st+s2
        return np.stack([p,j],axis=2),unit(h[p])+unit(h[j])
    kc,k=key(g,codes[:,:12],codes[:,:12])
    qc,q=key(t,codes[:,24:25],codes[:,25:26])
    vc=values[row,heard(g)]*st+codes[:,12:24]
    v=h[vc]
    if train:
        z=h[values[row,heard(t)]*st+codes[:,26:30]]
        return k,v,q,z
    refs=h[values*st+codes[:,26:26+width]]
    return k,v,q,kc,vc,qc,refs,mapping[row,t]
def training(i,h):
    r=np.random.default_rng(24240000+i)
    pieces=[episode(r,h,1024,2048,n,d,False,True) for n in range(1,7) for d in (0,1)]
    return [np.concatenate(x) for x in zip(*pieces)]
