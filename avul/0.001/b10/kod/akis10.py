"""Bir sonraki duyumu öngörme. Akışın gizli geçmişi öğrenciye girmez."""
import numpy as np
import guven9 as a,guven9b as b
R=np.array([.08,.25,.55,1.],dtype='f')
def world(r,h,n,train):
    # 26 duyum. Değişim ile bozulma oranları birbirinden bağımsız.
    # Yeni bir dizide öğrenci yeniden boş başlar. Soru türü veya zaman girişi yoktur.
    t=26
    rates=r.uniform(.005,.32,(n,1))
    noise=r.uniform(.03,.42,(n,1))
    changes=(r.random((n,t))<rates)
    changes[:,0]=False
    bad=r.random((n,t))<noise
    true=(r.integers(16,size=(n,1))+(changes*r.integers(1,16,(n,t))).cumsum(1))%16
    z=(true+bad*r.integers(1,16,(n,t)))%16
    st=1024 if train else 32
    style=r.integers(st,size=z.shape) if train else r.random((n,st)).argsort(1)[:,:t]
    packet=h[z*st+style]
    if train:return packet
    return packet,changes,bad,true
def traces(obs):
    # 4 ayrı zaman ölçeğinde yalnız geçmiş ve güncel veri kullanılır.
    x=a._unit(obs)
    mem=np.broadcast_to(x[:,0:1],(len(x),4,32)).copy()
    errors=np.zeros((len(x),2,4),'f')
    rate=np.array([.1,.5],'f')[None,:,None]
    out=[];arms=[];hist=[]
    for z in x[:,1:].transpose(1,0,2):
        y=a._unit(mem)
        inner=(y*z[:,None,:]).sum(-1)
        errors+=rate*((1.-inner[:,None,:])-errors)
        feat=(y@y.transpose(0,2,1)).reshape(len(y),16)
        out.append(np.concatenate((feat,inner,np.linalg.norm(mem,axis=-1)),axis=1))
        mem=mem+R[None,:,None]*(z[:,None,:]-mem)
        arms.append(a._unit(mem))
        hist.append(errors.reshape(len(y),8).copy())
    return [np.stack(q,axis=1) for q in (out,hist,arms)]
def fields(x,h):
    return [np.concatenate((x,h),axis=2),np.concatenate((x,np.zeros_like(h)),axis=2),
            np.zeros((*x.shape[:2],x.shape[2]+h.shape[2]),'f')]
def train(i,h,seed):
    # Girdilerin son bilgisi t. Eğitim hedefi t+1'de duyulan gürültülü gözlem.
    obs=world(np.random.default_rng(seed),h,1536,True)
    x,e,arms=traces(obs[:,:-1])
    target=a._unit(obs[:,2:]).reshape(-1,32)
    out=[]
    for feat in fields(x,e):
        out.extend(b._gate(np.random.default_rng(seed+500),feat.reshape(-1,32),arms.reshape(-1,4,32),target))
    return out
def infer(p,obs):
    x,e,arms=traces(obs)
    weights=[]
    for j,f in enumerate(fields(x,e)):
        v=a._mlp(p[8*j:8*j+8],f.reshape(-1,32))
        weights.append(a._soft(v).reshape(*x.shape[:2],4))
    return arms,weights
def auc(x,y):
    # İki grubu yalnız sayımda karşılaştır. Eşit değere yarım puan.
    z=np.sort(y)
    return .5*(np.searchsorted(z,x,side='left')+np.searchsorted(z,x,side='right')).mean()/len(z)
def exam(p,h,seed):
    obs,ch,noise,truth=world(np.random.default_rng(seed),h,640,False)
    arms,(full,plain,fixed)=infer(p,obs[:,:-1])
    assert np.isfinite(full).all() and np.allclose(full.sum(2),1.)
    # Kısa bir önek tek başına hesaplanınca aynı kararı vermeli.
    arm,s=infer(p,obs[:17,:13])
    assert np.array_equal(arm,arms[:17,:12]) and np.allclose(s[0],full[:17,:12],atol=2.e-6)
    assert np.allclose(fixed,fixed[:1,:1])
    target=a._unit(obs[:,2:])
    out={}
    for key,pay in [('uyar',full),('izsiz',plain),('sabit',fixed),('kaydir',np.roll(full,1,axis=0))]:
        pred=a._unit((pay[...,None]*arms).sum(2))
        out[key]=float((pred*target).sum(2)[:,4:].mean(dtype='d'))
    # Yalnız dış değerlendirme, gerçek değişim görüldüğünde / yalnız bozulma.
    first=ch[:,5:-1]&~noise[:,5:-1]
    second=~ch[:,5:-1]&noise[:,5:-1]
    w=full[:,4:]@R
    out.update(auc=float(auc(w[first],w[second])),gercek=float(w[first].mean()),
               yanilgi=float(w[second].mean()),n1=int(first.sum()),n0=int(second.sum()))
    return out
