"""REV9 C. A ve B okuyucularını yeni deneyimlerle harmanlayan pay ağı."""
import numpy as np
from avul9 import _unit,_F
import avul9b as B

def _views(x,m,pb,A):
    from algila8 import _attention
    pa=np.zeros_like(pb)
    n=m.sum(1)
    for t in range(1,8):
        j=(n==t)
        if j.any():pa[j,:t]=_attention(x[j,:t],A.att)[1]
    # İçeriğin gördüğümüz kısımlarındaki zaman ve tekrar bilgisi.
    cov=x@x.swapaxes(1,2)
    near=((cov+1)*.5)**8*(m[:,:,None]&m[:,None,:])
    loc=np.stack([pa,pb,m.astype('f'),(pa-pb)**2,
                  (near@pa[:,:,None])[:,:,0],(near@pb[:,:,None])[:,:,0],
                  (near.sum(2)-m)/n[:,None].astype('f')],axis=2)
    f=loc.reshape(-1,7,49)
    avg=f.mean(1,keepdims=True,dtype='d').astype('f')
    sq=(f*f).mean(1,keepdims=True,dtype='d').astype('f')
    f=np.concatenate([f,np.broadcast_to(avg,f.shape),np.broadcast_to(sq,f.shape)],2)
    return f.reshape(-1,147),pa,pb

def _share(params,f,teach=False):
    w,b,v,c=params
    def mm(x,y):return x@y if teach else np.einsum('ij,jk->ik',x,y,optimize=False)
    h=np.tanh(mm(f,w)+b)
    value=mm(h,v)+c
    return .5+.5*np.tanh(.5*value),h

def weights(params,mem,n,A):
    if mem.shape!=n.shape+(7,32) or n.shape[1]!=7 or ((n<1)|(n>7)).any():
        raise ValueError('Yedi kartın açık bakışları gerekli.')
    f,m,x=B._features(np.asarray(mem,'f'),n)
    feat,pa,pb=_views(x,m,B._run(params[:5],f,m)[0],A)
    share,_=_share(params[5:],feat)
    return (share*pa+(1-share)*pb).reshape(*n.shape,7)

def _grad(params,f,a,b,y):
    share,h=_share(params,f,True)
    z=b+share*(a-b)
    length=np.maximum(1.e-6,np.sqrt((z*z).sum(1,keepdims=True)))
    q=z/length
    dq=(q*(q*y).sum(1,keepdims=True)-y)/length
    ds=(dq*(a-b)).sum(1,keepdims=True)*share*(1.-share)/len(q)
    dh=(ds@params[2].T)*(1.-h*h)
    return [f.T@dh,dh.sum(0),h.T@ds,ds.sum(0)]

def _world(i,h,r,b,A):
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
    f,m,x=B._features(h[packet[:,:,2:]],n.reshape(b,7))
    return f,m,x,_unit(h[packet[:,:,:2]]).mean(2).reshape(-1,32)

def train(i,h,A,seed):
    prior=B.train(i,h,A,seed)
    # İkinci eğitim dizisi. A ve B'nin parametreleri bu aşamada güncellenmez.
    r=np.random.default_rng(np.random.SeedSequence([seed,9,3]))
    def init(a,b):return (r.standard_normal((a,b))/np.sqrt(a)).astype(_F)
    params=[init(147,14),np.zeros(14,_F),init(14,1),np.zeros(1,_F)]
    mm=[np.zeros_like(v) for v in params]
    vv=[np.zeros_like(v) for v in params]
    step=0
    for _ in range(8):
        f,m,x,y=_world(i,h,r,1536,A)
        feat,pa,pb=_views(x,m,B._run(prior,f,m,True)[0],A)
        a=np.einsum('nt,ntd->nd',pa,x)
        b=np.einsum('nt,ntd->nd',pb,x)
        for j in range(0,len(f),224):
            step+=1
            s=slice(j,j+224)
            grad=_grad(params,feat[s],a[s],b[s],y[s])
            lr=.003 if step<=288 else .001
            for w,u,v,g in zip(params,mm,vv,grad):
                u*=.9
                u+=.1*g
                v*=.999
                v+=.001*g*g
                w-=lr*(u/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1.e-7)
    assert all(np.isfinite(p).all() for p in params)
    return prior+params
