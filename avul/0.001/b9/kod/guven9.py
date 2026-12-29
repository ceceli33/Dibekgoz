"""Açık kayıtlarla iki aşamalı duyum tahmini. Çıktı sırasını METHODS verir."""
import numpy as np

METHODS=('old','free','full','content')
_F=np.float32

def _unit(x):
    return x/np.maximum(np.sqrt((x*x).sum(-1,keepdims=True)),1.e-8)

def _soft(z):
    w=np.exp(z-z.max(-1,keepdims=True))
    return w/w.sum(-1,keepdims=True)

def _observe(k,v,q,old,S):
    rows=np.arange(len(k))[:,None]
    idx=old.select(k,v)
    prior=np.zeros(k.shape[:2],bool);prior[rows,idx]=True
    free=S.select(k,v)
    a=old.recall(k[rows,idx],v[rows,idx],q)
    b=S.recall(k,v,free,q)
    c=S.recall(k,v,np.ones_like(free),q)
    x,y,r=map(_unit,(k,v,q))
    xx=x@x.transpose(0,2,1)
    yy=y@y.transpose(0,2,1)
    rq=r@x.transpose(0,2,1)
    # Her alan için aynı iki sorunsuz sürekli benzerlik ölçeği.
    f=[rq,rq-rq.max(-1,keepdims=True)]
    nodes=[prior,free]
    eye=np.eye(12,dtype=_F)[None]
    for t in (4.,16.):
        u,w,p=[np.exp(t*(z-1)) for z in (xx,yy,rq)]
        u*=1-eye
        w*=1-eye
        nodes.extend(z.sum(2) for z in (u,w,u*w))
        nodes.extend((u.max(2),w.max(2),(u*w).max(2)))
        f.extend([p,p@u,p@w,p@(u*w)])
    for z in nodes:
        f.append(np.broadcast_to(z[:,None],rq.shape))
    # Geçmişe ait çoğaltılmış özetler, sorgular arası özet yok.
    base=np.stack(nodes,axis=-1)
    global_x=np.concatenate([base.mean(1),base.std(1)],axis=1)
    f=np.stack(f,axis=-1).astype(_F)
    return f,global_x,y,np.stack([a,b,c],axis=2)

def _gate_inputs(f,summary,y,raw,learned):
    values=np.concatenate([raw,learned[:,:,None,:]],axis=2)
    norm=np.sqrt((values*values).sum(-1))
    v=_unit(values)
    cross=v@v.transpose(0,1,3,2)
    affect=np.einsum('btjd,brd->btjr',v,y)
    support=np.concatenate([affect.max(-1),affect.mean(-1),
                  (affect*f[:,:,None,:,2]).sum(-1),
                  (affect*f[:,:,None,:,6]).sum(-1)],axis=2)
    features=np.concatenate([np.broadcast_to(summary[:,None],(*f.shape[:2],summary.shape[1])),
                 f[:,:,:,:10].mean(2),f[:,:,:,:10].max(2),norm,
                 cross.reshape(*f.shape[:2],16),support],axis=2)
    return features,v

def _mlp(net,x,save=False):
    mean,scale,a,b,c,d,e,g=net
    z=(x-mean)/scale
    u=np.tanh(z@a+b)
    v=np.tanh(u@c+d)
    y=v@e+g
    return (y,z,u,v) if save else y

def _fit(r,x,v,target,gate):
    n,d=x.shape
    def w(a,b):return (r.standard_normal((a,b))/np.sqrt(a)).astype(_F)
    def z(n):return np.zeros(n,_F)
    mean=x.mean(0,dtype='d').astype(_F)
    scale=np.sqrt(x.var(0,dtype='d')+.0025).astype(_F)
    out=4 if gate else 1
    params=[w(d,24),z(24),w(24,12),z(12),w(12,out),z(out)]
    net=[mean,scale,*params]
    m=[np.zeros_like(p) for p in params]
    s=[p.copy() for p in m]
    pairs=np.arange(len(target)*v.shape[1]).reshape(len(target),v.shape[1])
    step=0
    for _ in range(4 if gate else 3):
        order=r.permutation(len(target))
        for pos in range(0,len(order),256):
            step+=1
            ix=order[pos:pos+256]
            x0=x[ix] if gate else x[pairs[ix].ravel()]
            logits,z0,u0,v0=_mlp(net,x0,True)
            weight=_soft(logits.reshape(len(ix),-1))
            src=v[ix]
            pred=(weight[:,None]@src)[:,0]
            # Yalnız daha sonra gelen duyumla ortalama kare tahmin kaybı.
            dot=np.einsum('bd,bjd->bj',pred-target[ix],src)
            dy=(weight*(dot-(weight*dot).sum(-1,keepdims=True))/len(ix)).reshape(logits.shape)
            dv=(dy@params[4].T)*(1-v0*v0)
            du=(dv@params[2].T)*(1-u0*u0)
            grads=(z0.T@du,du.sum(0),u0.T@dv,dv.sum(0),v0.T@dy,dy.sum(0))
            for a,b,c,g in zip(params,m,s,grads):
                b*=.9;b+=.1*g
                c*=.999;c+=.001*g*g
                a-=.005*(b/(1-.9**step))/(np.sqrt(c/(1-.999**step))+1.e-7)
    return net

def _content(net,f,y):
    scores=_mlp(net,f.reshape(-1,f.shape[-1])).reshape(f.shape[:-1])
    return _soft(scores)@y

def train(i,h,old,S,seed):
    from deneyim8 import episode
    r=np.random.default_rng(seed)
    def examples(batch):
        for n in range(1,7):
            for dual in (0,1):
                k,v,q,z=episode(r,h,1024,batch,n,dual,False,True)
                yield (*_observe(k,v,q,old,S),_unit(z))
    def fit_piece(batch,net):
        xs=[];ys=[];zs=[]
        for f,summary,y,raw,z in examples(batch):
            if net is None:
                x=f.reshape(-1,f.shape[-1])
                src=np.repeat(y,z.shape[1],axis=0)
            else:
                feat,vals=_gate_inputs(f,summary,y,raw,_content(net,f,y))
                x=feat.reshape(-1,feat.shape[-1])
                src=vals.reshape(-1,4,32)
            xs.append(x);ys.append(src);zs.append(z.reshape(-1,32))
        return _fit(r,np.concatenate(xs),np.concatenate(ys),np.concatenate(zs),net is not None)
    first=fit_piece(768,None)
    return first+fit_piece(512,first)

def infer(params,k,v,q,old,S):
    f,summary,y,raw=_observe(k,v,q,old,S)
    feat,vals=_gate_inputs(f,summary,y,raw,_content(params[:8],f,y))
    trust=_soft(_mlp(params[8:],feat.reshape(-1,feat.shape[-1])).reshape(*q.shape[:2],4))
    return (trust[...,None]*vals).sum(2),trust,vals
