"""Etiketsiz, paylaşımlı küçük dönüşümler. Öğrenciye yalnız algı yönleri gelir.
Sabit mimari varsayımı simetrik iki girişli hücrelerin tekrar kullanımıdır.
Ara değerin anlamı, işlevler ve izlenecek yol için hedef verilmez.
"""
import numpy as np

def project(a,angle):
    x=a.reshape(*a.shape[:-1],-1,2)
    if angle:return np.arctan2(x[...,0],x[...,1])
    return np.divide(x[...,0],x[...,1],out=np.zeros_like(x[...,0]),where=x[...,1]!=0)
def build(x,q,y,angle):
    full=np.concatenate((x,np.concatenate((q,y),1)[:,None]),1)
    val=project(full,angle)
    return val[:,:,:3],val[:,:,3],np.any(full!=0,axis=2)
def raw(a,b):
    return np.stack((a,b),axis=-1).reshape(-1,2)
def layer(p,x):
    z=x@p['in']+p['bias'];z2=x@p['in'][::-1]+p['bias']
    t=(np.maximum(z,0)+np.maximum(z2,0))*.5
    return t@p['out']+p['offset'],(x,z,z2,t)
def back(p,cache,dy):
    x,z,z2,t=cache
    d=(dy@p['out'].T)*.5
    l=d*(z>0);r=d*(z2>0)
    g={'out':t.T@dy,'offset':dy.sum(0),'in':x.T@l+(x.T@r)[::-1],'bias':l.sum(0)+r.sum(0)}
    return g,l@p['in'].T+r@p['in'][::-1].T
def forward(p,x,zero=False):
    n,s,_=x.shape
    v,c1=layer(p,raw(x[:,:,[1,2,0]],x[:,:,[2,0,1]]))
    if zero:v=np.zeros_like(v)
    h=v.shape[1]
    r,c2=layer(p,raw(v,np.broadcast_to(x.reshape(-1,1),v.shape)))
    return r.reshape(n,s,3*h*h), (c1,c2)
def dist(z,y,mask,scale,robust):
    err=(z-y[:,:,None])/scale
    sq=err*err
    if robust:
        loss=2*np.log1p(sq/3)
        der=4*err/(scale*(3+sq))
    else:
        loss=.5*sq
        der=err/scale
    energies=(loss*mask[:,:,None]).sum(1)
    e=np.exp(energies.min(1,keepdims=True)-energies)
    probs=e/e.sum(1,keepdims=True)
    return probs,der*mask[:,:,None]
def fit(x,q,y,seed,steps,batch_seed=None,width=16,cells=5,lr=.009,batch=40,scale=.135,angle=False,robust=True):
    ran=np.random.default_rng(seed)
    rng=np.random.default_rng(batch_seed if batch_seed is not None else seed+3)
    a,b,m=build(x,q,y,angle)
    p=dict(bias=ran.normal(0,.48,width).astype('f'),
           offset=ran.normal(0,.6,cells).astype('f'),
           **{'in':ran.normal(0,.75,(2,width)).astype('f'),'out':ran.normal(0,1.25/width**.5,(width,cells)).astype('f')})
    mom={k:np.zeros_like(v) for k,v in p.items()};var={k:np.zeros_like(v) for k,v in p.items()}
    for j in range(1,steps+1):
        i=rng.integers(len(x),size=batch);step=j/steps
        z,(c1,c2)=forward(p,a[i])
        std=scale*(1+1.4*max(0.,1-step*3))
        prob,delta=dist(z,b[i],m[i],std,robust)
        dy=delta*(prob/batch)[:,None,:]
        g,dx=back(p,c2,dy.reshape(-1,cells))
        f,_=back(p,c1,dx[:,0].reshape(-1,cells))
        rate=lr*min(1.,.1+3*(1-step))*np.sqrt(1-.999**j)/(1-.9**j)
        for k in p:
            grad=g[k]+f[k]
            mom[k]*=.9;mom[k]+=.1*grad
            var[k]*=.999;var[k]+=.001*grad*grad
            p[k]-=rate*mom[k]/(np.sqrt(var[k])+1e-8)
    return dict(p,scale=np.array(scale,dtype='f'),angle=np.array(angle),robust=np.array(robust))
def predict(p,x,q,zero=False):
    y=np.zeros((len(q),2),'f')
    a,b,m=build(x,q,y,bool(p['angle']))
    m[:,-1]=False
    for start in range(0,len(y),192):
        sl=slice(start,start+192)
        z,_=forward(p,a[sl],zero)
        prob,_=dist(z,b[sl],m[sl],float(p['scale']),bool(p['robust']))
        r=z[:,-1] if p['angle'] else np.arctan(z[:,-1])
        y[sl]=np.stack(((prob*np.sin(r)).sum(1),(prob*np.cos(r)).sum(1)),1)
    norm=np.linalg.norm(y,axis=1,keepdims=True)
    np.divide(y,norm,out=y,where=norm>0)
    y[norm[:,0]==0]=(1,0)
    return y
