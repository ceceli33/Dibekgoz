"""Yeni sinir ağlarının girdisi yalnız gözlenen yönler ve ağın kendi iç etkinliğidir."""
import numpy as np
import mind,deep,compose,relay,brain10
def logits(M,f):
    x=np.clip((np.log1p(10*f)-M['mu'])/M['sd'],-6,6)
    return np.tanh(x@M['u']+M['v'])@M['w']+M['b']
def unit(x):
    return x/np.maximum(1.e-20,np.linalg.norm(x,axis=1,keepdims=True))
def pos(y,c):
    return deep.nearest(c,deep.toval(y).ravel())
def first(net,x,q):
    b,a,k,pair,m=net
    # Ortak ilk öncül, sonraki görüşlerde yeniden hesaplanmaz.
    base=brain10.joint.prior(b,a,x,q)
    ids=(0,*a,*k) if k else (0,)
    post=brain10.gather(b,ids,x,q)
    y=brain10.joint.merge(post,base,a,k)
    f=describe(y,base,post,m['knots'])
    return y,f,base
def describe(y,base,post,c):
    v=mind.angle(y);t=mind.angle(base)
    r=np.arctan(c)
    d=np.sort(abs(v[:,None]-r[None]),axis=1)
    feats=[d[:,0]/(d[:,0]+d[:,1]+1e-9),d[:,0],abs(v-t)]
    est=[]
    for a,w,e in post.values():
        gap=abs(a-v[:,None])
        best=np.argmax(w,axis=1)
        est.append(np.stack([np.log1p(-e.clip(max=0)),w.max(1),-(w*np.log(w+1.e-20)).sum(1),
              (w*gap).sum(1),(w*gap*gap).sum(1)**.5,abs((w*a).sum(1)-v),
              gap[np.arange(len(gap)),best],(w*(deep.nearest(r,a)!=deep.nearest(r,v)[:,None])).sum(1)],1))
    mat=np.stack(est,axis=1)
    return np.column_stack([*feats,mat.min(1),mat.mean(1),mat.max(1)]).astype('d')
def distilled(m,x,q):
    # 0.006'nın damıtılmış ağının tahmini ve kendi kanıtları.
    ans=[];info=[]
    for i in range(0,len(q),128):
        a,b,mask=compose.build(x[i:i+128],q[i:i+128],np.zeros((len(q[i:i+128]),2),'f'),False)
        pred=compose.forward(m,m['z'][deep.nearest(m['knots'],a)])[0]
        target=m['z'][deep.nearest(m['knots'],b[:,:-1])]
        err=(pred[:,:-1]-target[...,None])/.052
        ll=np.log((1+err**2/3)**-2+.00065)*mask[:,:-1,None]
        score=ll.sum(1)
        idx=deep.nearest(m['z'],pred[:,-1])
        score-=np.log1p(((pred[:,-1]-m['z'][idx])/.090)**2)
        w=np.exp((score-score.max(1,keepdims=True))/.65)
        acc=np.zeros((len(w),len(m['z'])),float)
        np.add.at(acc,(np.arange(len(w))[:,None],idx),w)
        a=m['knots'][acc.argmax(1)]
        ans.append(unit(np.stack((a,np.ones_like(a)),axis=1)))
        acc/=acc.sum(1,keepdims=True)
        info.append(np.stack([-score.max(1),acc.max(1),-(acc*np.log(acc+1e-15)).sum(1),
            np.sort(acc,axis=1)[:,-2],np.min(np.sum(np.abs(err)*mask[:,:-1,None],axis=1),axis=1),
            np.min(np.max(np.abs(err)*mask[:,:-1,None],axis=1),axis=1)],1))
    return np.concatenate(ans),np.concatenate(info)
def expand(net,x,q,y,f,base):
    b,a,k,pair,m=net
    ids=(0,*a,*pair)
    post=brain10.joint.gather({j:b[j] for j in ids},x,q)
    yp=brain10.joint.merge(post,base,a,pair)
    fp=describe(yp,base,post,m['knots'])
    yd,fd=distilled(m,x,q)
    angles=np.stack([mind.angle(t) for t in (y,yp,yd)],axis=1)
    classes=np.stack([pos(t,m['knots']) for t in (y,yp,yd)],axis=1)
    dif=np.abs(angles-angles[:,[1,2,0]])
    agreement=classes==classes[:,[1,2,0]]
    return np.stack([y,yp,yd],axis=1),np.column_stack([f,fp,fd,dif,agreement])
def call(g,f):
    z=logits(g,f)
    return z.argmax(1).astype(bool),z[:,1]-z[:,0]
def select(h,options,features):
    z=logits(h,features)
    index=z.argmax(1)
    return options[np.arange(len(index)),index],index
def act(net,g,h,x,q):
    y,f,base=first(net,x,q)
    on,risk=call(g,f)
    pred=y.copy();which=np.zeros(len(y),int)
    if on.any():
        opt,u=expand(net,x[on],q[on],y[on],f[on],base[on])
        pred[on],which[on]=select(h,opt,u)
    return pred,y,on,risk,which,f,base
