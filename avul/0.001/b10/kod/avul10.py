"""AVUL 10. Açık gözlemleri erken duyumlar ve birlikte değişimden tartar."""
import numpy as np
import avul9c as C
from avul9 import _unit
_F=np.float32

def _evidence(prior,f,m,x,A,teach=False):
    pb=C.B._run(prior[:5],f,m,teach)[0]
    fc,pa,pb=C._views(x,m,pb,A)
    g,_=C._share(prior[5:],fc,teach)
    p=g*pa+(1-g)*pb
    # C'nin dondurulan ağırlıklarından içeriğin kartlar arası uyumu.
    z=np.einsum('nt,ntd->nd',p,x).reshape(-1,7,32)
    raw=x.reshape(-1,7,7,32)
    peer=np.sort(np.einsum('bctd,bkd->bctk',raw,_unit(z),optimize=False),axis=-1)
    # Zamanda komşu çekimler arasındaki uyum. Görülmeyen alanlar sıfır.
    near=np.einsum('ntd,nsd->nts',x,x)
    curve=((near+1)*.5)**8*(m[:,:,None]&m[:,None,:])
    seq=np.stack([pa,pb,p,curve[:,0],(curve@p[:,:,None])[...,0]],axis=-1)
    trace=seq.reshape(-1,7,35)
    summary=trace.mean(1,keepdims=True,dtype='d').astype(_F)
    # Her gözleme aynı işlev uygulanır, kart rolü veya doğru şık yok.
    features=np.concatenate([f,seq,peer.reshape(-1,7,7),
             np.broadcast_to(summary.reshape(-1,1,1,35),(*raw.shape[:3],35)).reshape(-1,7,35)],axis=2)
    return features[m],p

def _score(net,feat,m,p,train=False):
    a,b,d,e,w=net
    def mm(u,v):
        return u@v if train else np.einsum('ij,jk->ik',u,v,optimize=False)
    u=np.tanh(mm(feat,a)+b)
    v=np.tanh(mm(u,d)+e)
    # Öğrenilen çarpan C'nin her açık gözleme verdiği payı düzeltir.
    s=np.full(m.shape,-np.inf,dtype=feat.dtype)
    s[m]=mm(v,w)[:,0]
    q=np.exp(s-s.max(1,keepdims=True))*p
    q/=q.sum(1,keepdims=True)
    return q,u,v

def weights(params,mem,n,A):
    if mem.shape!=n.shape+(7,32) or n.shape[1]!=7 or ((n<1)|(n>7)).any():
        raise ValueError('Yedi kart ve 1–7 açık gözlem gerekli.')
    f,m,x=C.B._features(np.asarray(mem,dtype='f'),n)
    t,p=_evidence(params[:9],f,m,x,A)
    return _score(params[9:],t,m,p)[0].reshape(mem.shape[:-1])

def _grad(net,feat,m,p,x,target):
    q,u,v=_score(net,feat,m,p,True)
    z=np.einsum('nt,ntd->nd',q,x)
    norm=np.maximum(1.e-6,np.sqrt((z*z).sum(1,keepdims=True)))
    h=(z/norm).reshape(-1,7,32)
    # İki gizli duyumun ortalamasına ve her sırasız kart
    # çiftinin bu ortalamalar arasındaki iç çarpımına dayalı kayıp.
    y=target.reshape(-1,7,32)
    diff=h@h.swapaxes(-1,-2)-y@y.swapaxes(-1,-2)
    err=(diff@h)/6-y
    delta=((err-h*(err*h).sum(2,keepdims=True)).reshape(-1,32))/norm
    dq=np.einsum('ntd,nd->nt',x,delta)
    ds=(q*(dq-(q*dq).sum(1,keepdims=True))/len(q))[m,None]
    dv=(ds@net[4].T)*(1.-v*v)
    du=(dv@net[2].T)*(1.-u*u)
    return [feat.T@du,du.sum(0),u.T@dv,dv.sum(0),v.T@ds]

def train(i,h,A,seed,prior):
    if h.shape!=(16384,32) or len(prior)!=9:raise ValueError('Eğitim bankası ve C ağırlıkları gerekli.')
    r=np.random.default_rng(seed)
    def rand(k,l):return (r.standard_normal((k,l))/k**.5).astype(_F)
    net=[rand(124,24),np.zeros(24,_F),rand(24,12),np.zeros(12,_F),np.zeros((12,1),_F)]
    mm=[np.zeros_like(w) for w in net]
    vv=[np.zeros_like(w) for w in net]
    step=0
    for _ in range(14):
        f,m,x,y=C._world(i,h,r,1536,A)
        feat,p=_evidence(prior,f,m,x,A,True)
        offset=0
        for j in range(0,len(m),224):
            step+=1
            s=slice(j,j+224)
            last=offset+int(m[s].sum())
            grads=_grad(net,feat[offset:last],m[s],p[s],x[s],y[s])
            offset=last
            rate=.003 if step<=480 else .0008
            for w,u,v,g in zip(net,mm,vv,grads):
                u*=.9
                u+=.1*g
                v*=.999
                v+=.001*g*g
                w-=rate*(u/(1.-.9**step))/(np.sqrt(v/(1.-.999**step))+1.e-7)
    assert all(np.isfinite(a).all() for a in net)
    return [p.copy() for p in prior]+net
