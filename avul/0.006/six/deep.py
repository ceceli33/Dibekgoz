"""Örtük koordinat ve ortak hücrelerin etiketsiz damıtılması. Yalnız görünür eğitim çiftleri."""
import numpy as np
import compose,relay
def nearest(c,x):return np.searchsorted((c[:-1]+c[1:])*.5,x)
def toval(x):
    v=x.reshape(*x.shape[:-1],-1,2)
    return v[...,0]/np.where(v[...,1]!=0,v[...,1],1)
def start(blocks,x,r):
    # Sadece öğrencinin kendi ağırlıkları ve derslerin görünen gözlemleri
    maps=[b for j,b in blocks.items() if j!=9]
    k=maps[0]['knots'].size
    knots=np.median([b['knots'] for b in maps if len(b['knots'])==k],axis=0)
    z=np.median([relay.warp(knots,b['curve'])[0] for b in maps],axis=0)
    z=z/z.std()
    d=toval(x[np.any(x!=0,-1)])
    pairs=nearest(knots,d[r.permutation(len(d))[:512],:2])
    # Kendi hücrelerinin tepki imzalarını karşılaştır.
    signatures=[]; Ws=[]
    for b in maps:
        v=relay.warp(knots,b['curve'])[0]
        signatures.extend((compose.layer(b,v[pairs])[0]/v.std()).T)
        Ws.append(b['in'])
    sig=np.array(signatures,dtype='d')
    k0=len(sig)
    dist=np.maximum(0,np.square(sig).mean(1)[:,None]+np.square(sig).mean(1)[None]-2*(sig@sig.T)/sig.shape[1])**.5
    alive=np.ones(k0,bool);peaks=[]
    while alive.any() and len(peaks)<8:
        neighbors=(dist<.34)&alive[None,:]
        i=np.argmax(neighbors.sum(1)*alive)
        use=neighbors[i]
        if use.sum()<3:break
        peaks.append(np.median(sig[use],axis=0))
        alive[use]=False
    assert len(peaks)>=2
    # Ortak doğrultular eski ReLU nöronlarından. Dışarıdan işlem tablosu eklenmez.
    W=np.concatenate(Ws,1).astype('d')
    W/=np.maximum(np.linalg.norm(W,axis=0),1e-9)
    W=W[:,np.argsort(np.arctan2(W[1],W[0]))]
    W=W[:,np.linspace(0,W.shape[1]-1,32).astype(int)]
    h=(np.maximum(0,z[pairs]@W)+np.maximum(0,z[pairs]@W[::-1]))*.5
    O=np.linalg.lstsq(h,np.array(peaks).T,rcond=.001)[0]
    model={'in':W.copy(),'out':O,'offset':np.zeros(len(peaks)), 'bias':np.zeros(W.shape[1]),'z':z.astype('d'),'knots':knots}
    return model
def learn(model,x,q,y,steps=100,observer=None):
    full=np.concatenate((x,np.concatenate((q,y),1)[:,None]),1)
    ids=nearest(model['knots'],toval(full))
    valid=np.any(full!=0,axis=2)
    params=('in','out','z')
    mom={k:np.zeros_like(model[k]) for k in params}
    var={k:np.zeros_like(model[k]) for k in params}
    hist=[]
    for t,ix in enumerate(np.array_split(np.arange(len(q)),steps),1):
        u=model['z'][ids[ix]]
        z,(c1,c2)=compose.forward(model,u[:,:,:3])
        std=.055+.14*(1-t/steps)**2
        post,delta=compose.dist(z,u[:,:,3],valid[ix],std,True)
        dy=delta*(post/len(ix))[:,None,:]
        g,dx=compose.back(model,c2,dy.reshape(-1,model['out'].shape[1]))
        f,dl=compose.back(model,c1,dx[:,0].reshape(-1,model['out'].shape[1]))
        inp=dx[:,1].reshape(len(ix),6,3,-1).sum(-1)
        dl=dl.reshape(len(ix),6,3,2)
        inp+=dl[:,:,[2,0,1],0]+dl[:,:,[1,2,0],1]
        d=np.concatenate((inp,-dy.sum(2,keepdims=True)),-1)
        g['z']=np.bincount(ids[ix].ravel(),d.ravel(),minlength=len(model['z']))
        for k in params:
            v=g[k]+f.get(k,0)
            mom[k]=.8*mom[k]+.2*v
            var[k]=.96*var[k]+.04*v*v
            rate=(.013 if k=='z' else .002)*(.06+.94*(1-t/steps))
            model[k]-=rate*mom[k]/(np.sqrt(var[k])+1.e-8)
        model['z']/=model['z'].std()
        assert np.all(np.diff(model['z'])>0)
        if observer is not None:observer(model)
        hist.append(float(np.mean(np.min((np.log1p(((z-u[:,:,3,None])/.1)**2)*valid[ix,:,None]).sum(1),1))))
    return hist
