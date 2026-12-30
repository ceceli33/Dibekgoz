"""Çift taraflı görsel hedef tahmini. Ağın eğitim arayüzü yalnız etkinlikleri alır."""
import numpy as np
def act(x):
    v=1/(1+np.exp(-x.clip(-50,50)))
    return x*v,v
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-6)
def grad(x,u,g):
    return (g-(u*g).sum(-1,keepdims=True)*u)/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-6)
def forward(p,a):
    w,f,b,m,c,q,e=p
    h=a@w
    u=unit(h)
    z=u[:,:12].reshape(len(a),-1)
    i,r=act(z@f+b)
    j,s=act(i@m+c)
    y=j@q+e
    return unit(y),(h,u,z,i,r,j,s,y)
def fit(obs,seed,dim,steps):
    rng=np.random.default_rng(13199+seed)
    d,h=16,128
    def mat(m,n):return rng.normal(0,(1.5/m)**.5,(m,n)).astype('f')
    def bias(n):return np.zeros(n,'f')
    p=[mat(dim,d),mat(12*d,h),bias(h),mat(h,h),bias(h),mat(h,d),bias(d)]
    m=[np.zeros_like(t) for t in p]
    v=[w.copy() for w in m]
    for it in range(1,steps+1):
        a=next(obs)
        w,F,b,M,c,Q,e=p
        bsz=len(a)
        u,(m0,y0,z,i,r,j,s,y)=forward(p,a)
        target=y0[:,12]
        sim=(u@target.T)*10.
        exp=np.exp(sim)
        g=exp/exp.sum(1,keepdims=True)
        g.flat[::bsz+1]-=1
        g*=10./bsz
        dy=grad(y,u,g@target)
        dj=(dy@Q.T)*(s+j*(1-s))
        di=(dj@M.T)*(r+i*(1-r))
        dz=np.empty_like(m0)
        dz[:,:12]=(di@F.T).reshape(bsz,12,d)
        dz[:,12]=g.T@u
        dm=grad(m0,y0,dz)
        du=a.reshape(-1,dim).T@dm.reshape(-1,d)
        updates=[du,z.T@di,di.sum(0),i.T@dj,dj.sum(0),j.T@dy,dy.sum(0)]
        lr=(.0025 if it<steps*.8 else .0009)*np.sqrt(1.-.999**it)/(1-.9**it)
        for k,t,b1,b2 in zip(p,updates,m,v):
            b1*=.9;b1+=.1*t
            b2*=.999;b2+=.001*t*t
            k-=lr*b1/(np.sqrt(b2)+1e-8)
    assert all(np.isfinite(t).all() for t in p)
    return p
