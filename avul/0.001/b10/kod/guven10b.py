"""REV10 ikinci aday. Aynı dört okuyucuyla yoğunluğu dengeleyen beşinci öneri."""
import numpy as np
import guven9 as a
import guven9b as b
import guven10
import serbest10

METHODS=guven10.METHODS+('tasima',)
_F=np.float32

def _features(net,k,v,q,old,S):
    # İlk 324 ölçü ve ilk dört yön, birinci adaydan değişmeden gelir.
    init,arms=guven10._features(net,k,v,q,old,S)
    fifth=serbest10.predict(k,v,q)
    u=a._unit(fifth)
    y=a._unit(v)
    x,r=a._unit(k),a._unit(q)
    norm=np.sqrt((fifth*fifth).sum(-1,keepdims=True))
    agree=(arms*u[:,:,None]).sum(-1)
    hit=u@y.transpose(0,2,1)
    rq=r@x.transpose(0,2,1)
    add=[hit.max(-1),hit.mean(-1)]
    # Beşinci tahmine aynı iki sürekli ölçekte geçmiş desteğini uygula.
    for tau in (4.,16.):
        src=np.exp((rq-1)*tau)
        dst=np.exp((hit-1)*tau)
        both=src*dst
        add.extend([(src*hit).sum(-1),both.sum(-1),both.max(-1),
                    dst.sum(-1),((1-src)*dst).max(-1)])
    # Aynı yerel ölçekle beşinci önerinin kapsamını da hesapla.
    x,y,r,u=[v0.astype('d') for v0 in (x,y,r,u)]
    dx=serbest10._dist(x,x)
    dy=serbest10._dist(y,y)
    sx,sy=serbest10._scale(dx),serbest10._scale(dy)
    xx,yy=serbest10._affinity(dx,sx),serbest10._affinity(dy,sy)
    local=serbest10._affinity(serbest10._dist(r,x),sx)
    support=serbest10._affinity(serbest10._dist(u,y),sy)
    joint=(xx*yy).sum(2)
    row=(joint/xx.sum(2))[:,None];col=(joint/yy.sum(2))[:,None]
    common=local*support
    remote=(1-local)*support
    for z in (support,common,remote,common*row,common*col,remote*row):
        add.extend([z.sum(2),z.max(2)])
    return np.concatenate([init,norm,agree,np.stack(add,-1)],axis=-1).astype('f'),np.concatenate([arms,a._unit(fifth)[:,:,None]],axis=2)

# guven9b._gate ile aynı yordam, çıkış sayısı kaynak sayısıdır.
def _gate(r,feat,v,z):
    d=feat.shape[-1]
    def weight(n,j):return (r.standard_normal((n,j))/np.sqrt(n)).astype(_F)
    mean=feat.mean(0,dtype='d').astype(_F)
    scale=np.sqrt(feat.var(0,dtype='d')+.001).astype(_F)
    zeros=lambda n:np.zeros(n,_F)
    params=[weight(d,32),zeros(32),weight(32,16),zeros(16),weight(16,len(METHODS)),zeros(len(METHODS))]
    net=[mean,scale,*params]
    m=[np.zeros_like(p) for p in params]
    s=[u.copy() for u in m]
    step=0
    for epoch in range(5):
        order=r.permutation(len(z))
        for i in range(0,len(order),256):
            step+=1
            ix=order[i:i+256]
            logits,x,b,c=a._mlp(net,feat[ix],True)
            pay=a._soft(logits)
            src=v[ix]
            pred=(pay[:,None]@src)[:,0]
            length=np.maximum(np.sqrt((pred*pred).sum(1,keepdims=True)),1.e-7)
            unit=pred/length
            grad=(unit*(unit*z[ix]).sum(1,keepdims=True)-z[ix])/length
            risk=np.einsum('bd,bjd->bj',grad,src)
            dy=pay*(risk-(pay*risk).sum(1,keepdims=True))/len(ix)
            dc=(dy@params[4].T)*(1-c*c)
            db=(dc@params[2].T)*(1-b*b)
            grads=(x.T@db,db.sum(0),b.T@dc,dc.sum(0),c.T@dy,dy.sum(0))
            lr=.004 if epoch<4 else .001
            for w,p,h,g in zip(params,m,s,grads):
                p*=.9;p+=.1*g
                h*=.999;h+=.001*g*g
                w-=lr*(p/(1-.9**step))/(np.sqrt(h/(1-.999**step))+1.e-7)
    return net

def train(i,h,old,S,seed,prior):
    # Önceki içerik kaynaklarını güncellemeden sakla. Eski güven ağı kullanılmaz.
    net=[np.array(p,copy=True) for p in prior[:8]]
    r=np.random.default_rng(seed)
    xs=[];ys=[];zs=[]
    for n in range(1,7):
        for d in (0,1):
            k,v,q,z=b._future(r,h,n,d,1536)
            x,y=_features(net,k,v,q,old,S)
            xs.append(x.reshape(-1,x.shape[-1]))
            ys.append(y.reshape(-1,len(METHODS),32))
            zs.append(a._unit(z).reshape(-1,32))
    gate=_gate(r,np.concatenate(xs),np.concatenate(ys),np.concatenate(zs))
    return net+gate

def infer(params,k,v,q,old,S):
    x,y=_features(params[:8],k,v,q,old,S)
    weights=a._soft(a._mlp(params[8:],x.reshape(-1,x.shape[-1])).reshape(*q.shape[:2],len(METHODS)))
    return (weights[...,None]*y).sum(2),weights,y
