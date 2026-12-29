"""REV9 tur 5. Açık çekimlere pay öngörüsü. İki geçmiş gözlemi yalnız kayıpta."""
import numpy as np
from avul9 import _unit,_F,_T
_E=np.eye(_T,dtype='f')

def _features(mem,n):
    mask=np.arange(_T)<n[...,None]
    x=_unit(np.where(mask[...,None],mem,_F(0)))
    b,c,t=mask.shape
    sim=x@x.swapaxes(-1,-2)
    openpair=mask[:,:,:,None]&mask[:,:,None,:]
    # Her zamanda aynı yakınlık ölçeği. En yakın eşleri sıra bilgisinden ayır.
    curve=(_F(.5)+sim*_F(.5))**8*openpair
    ordered=np.sort(curve,axis=-1)
    within=curve.sum(2)/n[...,None].astype(_F)
    # Küçük bir pano özeti. Diğer kartlardaki tekrar ve uzunluklar.
    def spread(v):return np.broadcast_to(v[:,:,None,:],(b,c,t,v.shape[-1]))
    context=np.concatenate([within,_E[n-1],ordered.sum(2)/n[...,None].astype(_F)],axis=2)
    global_c=context.mean(1,keepdims=True,dtype='d').astype(_F)
    # Kartlar arası içerik ilişkileri, kart kimliği ve rolünden bağımsızdır.
    avg=x.sum(2)/n[...,None].astype(_F)
    def compare(v):
        q=np.einsum('bctd,bkd->bctk',x,v,optimize=False)
        return np.sort(q,axis=-1)
    f=np.concatenate([sim,curve,ordered,np.broadcast_to(_E,(b,c,t,t)),
                      spread(within),spread(mask),spread(global_c),
                      compare(x[:,:,0]),compare(avg)],axis=3)
    return f.reshape(-1,_T,f.shape[-1]),mask.reshape(-1,_T),x.reshape(-1,_T,32)

def _run(params,f,m,teach=False):
    a,b,c,d,e=params
    def mul(x,y):
        if teach:return x@y
        return np.einsum('ij,jk->ik',x,y,optimize=False)
    x=f[m]
    u=np.tanh(mul(x,a)+b)
    v=np.tanh(mul(u,c)+d)
    score=np.full(m.shape,-np.inf,dtype=x.dtype)
    score[m]=mul(v,e).ravel()
    p=np.exp(score-score.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    return p,x,u,v

def weights(params,mem,n,A):
    mem=np.asarray(mem,dtype=_F)
    n=np.asarray(n)
    if n.ndim!=2 or n.shape[1]!=7 or mem.shape!=n.shape+(7,32) or ((n<1)|(n>7)).any():
        raise ValueError('Açık dizi boyutu')
    f,m,_=_features(mem,n)
    return _run(params,f,m)[0].reshape(mem.shape[:-1])

def _experience(i,h,r,b,A):
    from temel9 import o
    # Öğrencinin eski eğitim panoları. Hedef şık ve ilişki etiketini kullanma.
    start=o.board(i,r,b,False)[0]
    shape=(b,7,9)
    error=r.beta(.65,.65,(b,1,1))*.50
    jump=r.uniform(0,.24,(b,1,1))*(r.random((b,1,1))<.60)
    move=r.random(shape)<jump
    move[:,:,0]=False
    state=start[:,:,None]+np.maximum.accumulate(move,axis=2)*r.integers(1,16,size=(b,7,1))
    noise=(r.random(shape)<error)*r.integers(1,16,size=shape)
    seen=((state+noise)%16)*1024+r.integers(1024,size=shape)
    idx=seen[:,:,2:].reshape(-1,7)
    active=np.arange(len(idx))
    n=np.full(len(idx),7,'i')
    for t in range(1,7):
        if not len(active):break
        more=A.read(h[idx[active,:t]])[2]
        n[active[~more]]=t
        active=active[more]
    f,m,x=_features(h[seen[:,:,2:]],n.reshape(b,7))
    # İki önceki çekim de olağan bozulma ve geçiş sürecine tabidir.
    y=_unit(h[seen[:,:,:2]]).mean(2).reshape(-1,32)
    return f,m,x,y

def _grad(params,f,m,x,target):
    p,item,u,v=_run(params,f,m,True)
    z=np.einsum('nt,ntd->nd',p,x)
    length=np.maximum(1.e-6,np.sqrt((z*z).sum(1,keepdims=True)))
    y=z/length
    delta=(y*(y*target).sum(1,keepdims=True)-target)/length
    dp=np.einsum('ntd,nd->nt',x,delta)
    dz=(p*(dp-(p*dp).sum(1,keepdims=True))/len(p))[m,None]
    dv=(dz@params[4].T)*(1-v*v)
    du=(dv@params[2].T)*(1-u*u)
    return [item.T@du,du.sum(0),u.T@dv,dv.sum(0),v.T@dz]

def train(i,h,A,seed):
    if h.shape!=(16384,32):raise ValueError('Eğitim bankası gerekli')
    r=np.random.default_rng(seed)
    def rand(k,l):return (r.standard_normal((k,l))/k**.5).astype(_F)
    params=[rand(77,28),np.zeros(28,'f'),rand(28,14),np.zeros(14,'f'),rand(14,1)]
    mm=[np.zeros_like(w) for w in params]
    vv=[np.zeros_like(w) for w in params]
    step=0
    for _ in range(12):
        f,m,x,y=_experience(i,h,r,1536,A)
        for j in range(0,len(f),224):
            s=slice(j,j+224)
            grad=_grad(params,f[s],m[s],x[s],y[s])
            step+=1
            lr=.004 if step<=456 else .001
            for w,u,v,g in zip(params,mm,vv,grad):
                u*=.9
                u+=.1*g
                v*=.999
                v+=.001*g*g
                w-=lr*(u/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1.e-7)
    assert all(np.isfinite(w).all() for w in params)
    return params
