"""REV9. İlk etkinliğe dönük okuyucu. Yalnız açık zaman dizileri görünür."""
import numpy as np
_T=7
_J,_K=np.triu_indices(_T,1)
_F=np.float32

def _unit(x):
    return x/np.maximum(1.e-8,np.sqrt((x*x).sum(-1,keepdims=True)))

def _features(mem,n):
    mask=np.arange(_T)<n[...,None]
    # Kapalı kartları aritmetikten önce bırak. Her kartın zaman içi benzerliği.
    x=_unit(np.where(mask[...,None],mem,_F(0.)))
    pair=mask[...,_J]&mask[...,_K]
    corr=x@x.swapaxes(-2,-1)
    dots=corr[...,_J,_K]
    near=((_F(1.)+dots)*_F(.5))**8
    local=np.concatenate((mask,dots,near*pair),axis=2)
    # Diğer kartların yaşadığı benzerlik örüntüleri. Soru rolü veya kart
    # kimliği yok. Her kart aynı modelden, kendi panosu içinde ayrı geçer.
    shared=local.mean(1,keepdims=True,dtype='d').astype(_F)
    f=np.concatenate((local,np.broadcast_to(shared,local.shape)),axis=2)
    return f.reshape(-1,f.shape[2]),mask.reshape(-1,_T),x.reshape(-1,_T,32)

def _run(params,f,mask,teaching=False):
    a,b,c,d,e,g=params
    def mul(x,y):
        if teaching:return x@y
        return np.einsum('ij,jk->ik',x,y,optimize=False)
    u=np.tanh(mul(f,a)+b)
    v=np.tanh(mul(u,c)+d)
    z=np.where(mask,mul(v,e)+g,-np.inf)
    p=np.exp(z-z.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    return p,u,v

def weights(params,mem,n,A):
    """A açık bakış sayısını dışarıdan seçer. İçeride ek bakış yok."""
    mem=np.asarray(mem,dtype=_F)
    n=np.asarray(n)
    if mem.shape!=n.shape+(_T,32) or n.ndim!=2 or ((n<1)|(n>_T)).any():
        raise ValueError('Geçersiz açık geçmiş')
    f,m,_=_features(mem,n)
    p=_run(params,f,m)[0]
    return p.reshape(*n.shape,_T)

def _experience(h,r,b,A):
    # Gözlem ortamı. Kartların kimlikleri birbirinden bağımsız.
    shape=(b,7,8)
    error=r.uniform(0,.5,(b,1,1))
    jump=r.uniform(0,.20,(b,1,1))*(r.random((b,1,1))<.5)
    change=r.random(shape)<jump
    change[:,:,0]=False
    state=r.integers(16,size=(b,7,1))+np.maximum.accumulate(change,axis=2)*r.integers(1,16,size=(b,7,1))
    noise=(r.random(shape)<error)*r.integers(1,16,size=shape)
    seen=((state+noise)%16)*1024+r.integers(1024,size=shape)
    # Öğreniciye yalnız gözlenen çekimler girer. İlk çekim hesap dışında.
    ids=seen[:,:,1:].reshape(-1,_T)
    active=np.arange(len(ids))
    n=np.full(len(ids),_T,'i')
    for t in range(1,_T):
        if not len(active):break
        more=A.read(h[ids[active,:t]])[2]
        n[active[~more]]=t
        active=active[more]
    f,m,x=_features(h[seen[:,:,1:]],n.reshape(b,7))
    return f,m,x,_unit(h[seen[:,:,0]].reshape(-1,32))

def _grad(params,f,m,x,target):
    p,u,v=_run(params,f,m,True)
    z=np.einsum('nt,ntd->nd',p,x)
    length=np.maximum(1.e-6,np.sqrt((z*z).sum(-1,keepdims=True)))
    y=z/length
    # Öğrencinin ilk görmediği gözleme kosinüs kaybı.
    delta=(y*(y*target).sum(1,keepdims=True)-target)/length
    dp=np.einsum('ntd,nd->nt',x,delta)
    dz=p*(dp-(p*dp).sum(1,keepdims=True))/len(p)
    dv=(dz@params[4].T)*(1-v*v)
    du=(dv@params[2].T)*(1-u*u)
    return [f.T@du,du.sum(0),u.T@dv,dv.sum(0),v.T@dz,dz.sum(0)]

def train(i,h,A,seed):
    """Önceki çekimden sonra seçilen 1..7 gözlem. Yalnız eğitim bankası."""
    if h.shape!=(16384,32):raise ValueError('Eğitim bankası 16 × 1024 olmalı')
    r=np.random.default_rng(seed)
    def layer(a,b):
        return [(r.standard_normal((a,b))/np.sqrt(a)).astype(_F),np.zeros(b,_F)]
    params=layer(98,28)+layer(28,18)+layer(18,7)
    mm=[np.zeros_like(a) for a in params]
    vv=[np.zeros_like(a) for a in params]
    step=0
    for _ in range(12):
        f,m,x,y=_experience(h,r,1536,A)
        for start in range(0,len(f),224):
            step+=1
            s=slice(start,start+224)
            grad=_grad(params,f[s],m[s],x[s],y[s])
            lr=.004 if step<=456 else .001
            for w,j,k,g in zip(params,mm,vv,grad):
                j*=.9
                j+=.1*g
                k*=.999
                k+=.001*g*g
                w-=lr*(j/(1-.9**step))/(np.sqrt(k/(1-.999**step))+1.e-7)
    assert all(np.isfinite(a).all() for a in params)
    return params
