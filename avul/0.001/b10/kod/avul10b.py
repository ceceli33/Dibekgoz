"""AVUL 10B. Tek karttaki gözlemlerle dağılım kestirimi."""
import numpy as np
import avul9c as C
from avul9 import _unit
_F=np.float32
_J,_K=np.triu_indices(7,1)

def _kernel(dot):
    return ((_F(1)+dot)*_F(.5))**8

def _observe(prior,f,m,x,A,teach=False):
    # A ve C donuk. C geçmiş sürümdeki pano bilgilerini içerir.
    pb=C.B._run(prior[:5],f,m,teach)[0]
    fc,pa,pb=C._views(x,m,pb,A)
    g,_=C._share(prior[5:],fc,teach)
    pc=g*pa+(1.-g)*pb
    dot=x@x.swapaxes(1,2)
    sim=_kernel(dot)*(m[:,:,None]&m[:,None,:])
    # Yeni ağda kartlar arası gözlem, görev veya rol yok. Her konumu diğer
    # konumlarla karşılaştır. Kendi kendine benzerliği destekten çıkar.
    freq=(sim.sum(2)-sim.diagonal(axis1=1,axis2=2))/m.sum(1,keepdims=True).astype('f')
    feat=np.concatenate([dot[:,_J,_K],sim[:,_J,_K],freq,m,pa,pc],axis=1)
    return feat,pa,pc

def _predict(params,f,a,c,m,teach=False):
    w,b,v,d=params
    def dot(x,y):
        if teach:return x@y
        return np.einsum('ij,jk->ik',x,y,optimize=False)
    u=np.tanh(dot(f,w)+b)
    out=np.tanh(dot(u,v)+d)
    share=(1.+out[:,:1])*.5
    scale=1.+out[:,1:]
    p=share*a+(1.-share)*c
    log=np.log(np.maximum(1.e-18,p))
    score=np.where(m,scale*log,-np.inf)
    q=np.exp(score-score.max(1,keepdims=True))
    q/=q.sum(1,keepdims=True)
    return q,(u,out,p,log)

def weights(params,mem,n,A):
    if mem.shape!=n.shape+(7,32) or n.shape[1]!=7 or ((n<1)|(n>7)).any():
        raise ValueError('Açık bakışlar denetlenmeli')
    f,m,x=C.B._features(np.asarray(mem,'f'),n)
    feat,a,c=_observe(params[:9],f,m,x,A)
    return _predict(params[9:],feat,a,c,m)[0].reshape(*n.shape,7)

def _experience(i,h,r,b,A):
    from temel9 import o
    start=o.board(i,r,b,False)[0]
    shape=(b,7,9)
    error=r.uniform(0,.5,(b,1,1))
    rate=r.uniform(0,.2,(b,1,1))*(r.random((b,1,1))<.5)
    jump=(r.random(shape)<rate)
    jump[:,:,0]=False
    state=start[:,:,None]+np.maximum.accumulate(jump,axis=2)*r.integers(1,16,size=(b,7,1))
    noise=(r.random(shape)<error)*r.integers(1,16,size=shape)
    packet=((state+noise)%16)*1024+r.integers(1024,size=shape)
    views=packet[:,:,2:].reshape(-1,7)
    live=np.arange(len(views))
    n=np.full(len(views),7,'i')
    for t in range(1,7):
        if not len(live):break
        more=A.read(h[views[live,:t]])[2]
        n[live[~more]]=t
        live=live[more]
    f,m,x=C.B._features(h[packet[:,:,2:]],n.reshape(b,7))
    # Gizli iki bozuk duyum yalnız kayıp için kullanılır.
    y=_unit(h[packet[:,:,:2]].reshape(-1,2,32))
    near=_kernel(y@x.swapaxes(1,2))
    # Ayrı panodaki duyumların ortalama yakınlığı her iki hedefe ortak
    # arka plan koyar. Yalnız eğitimde, sabit bir güven kesmesi yok.
    bg=_kernel((y*np.roll(y,7,axis=0)).sum(2)).mean()
    return f,m,x,near+bg

def _grad(params,f,a,c,m,lik):
    q,(u,out,p,log)=_predict(params,f,a,c,m,True)
    ratio=lik/np.maximum((lik*q[:,None]).sum(2,keepdims=True),1.e-12)
    ds=q*(1.-ratio.mean(1))/len(q)
    share=((ds*(a-c)/np.maximum(p,1.e-18)).sum(1,keepdims=True))*.5*(1.+out[:,1:])
    scale=(ds*log).sum(1,keepdims=True)
    dz=np.concatenate([share,scale],axis=1)*(1.-out*out)
    du=(dz@params[2].T)*(1.-u*u)
    return [f.T@du,du.sum(0),u.T@dz,dz.sum(0)]

def train(i,h,A,seed,prior):
    if h.shape!=(16384,32) or len(prior)!=9:raise ValueError('Eğitim bankası ve C gerekli')
    r=np.random.default_rng(np.random.SeedSequence([seed,10,2]))
    params=[(r.standard_normal((70,16))/np.sqrt(70)).astype(_F),
            np.zeros(16,_F),np.zeros((16,2),_F),np.zeros(2,_F)]
    mm=[np.zeros_like(w) for w in params]
    vv=[np.zeros_like(w) for w in params]
    step=0
    for _ in range(12):
        f,m,x,target=_experience(i,h,r,1536,A)
        feat,a,c=_observe(prior,f,m,x,A,True)
        for j in range(0,len(f),224):
            step+=1
            s=slice(j,j+224)
            grad=_grad(params,feat[s],a[s],c[s],m[s],target[s])
            lr=.004 if step<=408 else .001
            for w,u,v,g in zip(params,mm,vv,grad):
                u*=.9
                u+=.1*g
                v*=.999
                v+=.001*g*g
                w-=lr*(u/(1.-.9**step))/(np.sqrt(v/(1.-.999**step))+1.e-7)
    assert all(np.isfinite(w).all() for w in params)
    return [w.copy() for w in prior]+params
