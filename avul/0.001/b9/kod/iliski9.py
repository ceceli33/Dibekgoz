"""Yeni bir bağlamda karşılık çıkarma. Tüm alanlar ve yollar için ortak model."""
from temel9 import np,prev,unit
def world(r,h,st,n,g=2,train=False,swap=False):
    row=np.arange(n)[:,None]
    # Her rolün ataması bağımsız ve her satırda değişir.
    keys,values,ctx=(r.random((n,16)).argsort(1)[:,:size] for size in (3*g,3*g,3))
    a=np.arange(g)
    left=np.concatenate([a,a+g,a+g,a+2*g,a+2*g])
    env=np.repeat([0,0,1,1,2],g)
    order=r.random((n,10*g)).argsort(1)
    key=left[order//2]
    context=env[order//2]
    ix=g*context+key%g
    level=r.uniform(0.,.18,(n,1)) if train else r.choice([0.,.08,.16],(n,1))
    noisy=(ix+(r.random(ix.shape)<level)*r.integers(1,3*g,ix.shape))%(3*g)
    if swap:noisy=np.where((key<g)&(noisy<g),(noisy+1)%g,noisy)
    # Sınavda aday ve soruların stilleri kayıtlardan farklıdır.
    if train:styles=r.integers(st,size=(n,44))
    else:styles=r.random((n,st)).argsort(1)
    base=styles[:,:20]
    j=np.arange(10*g)%20
    x=h[keys[row,key]*st+base[:,j]]
    c=h[ctx[row,context]*st+base[:,(j+7)%20]]
    y=h[values[row,noisy]*st+base[:,(j+13)%20]]
    ask=r.random((n,g)).argsort(1)
    query=h[keys[row,ask]*st+styles[:,20:21]]
    d=h[ctx[:,2:3]*st+styles[:,21:22]].repeat(g,axis=1)
    answer=2*g+((ask+int(swap))%g)
    assert not ((key<g)&(context==2)).any()
    if train:
        z=(answer+(r.random(ask.shape)<level)*r.integers(1,3*g,ask.shape))%(3*g)
        return x,c,y,query,d,h[values[row,z]*st+styles[:,22:23]]
    perm=r.random((n,3*g)).argsort(1)
    return x,c,y,query,d,h[values[row,perm]*st+styles[:,22:22+3*g]],perm.argsort(1)[row,answer],level

def layer(x,c,y,q,d,depth=4):
    x,c,y,q,d=map(unit,(x,c,y,q,d))
    def sim(a,b):
        return np.exp(np.minimum(0.,(a@b.transpose(0,2,1)-1)*np.float32(7.)))
    step=np.stack([sim(a,a) for a in (x,c,y)],1)
    step/=step.sum(-1,keepdims=True)
    g=np.stack([sim(q,x),sim(d,c)],axis=2)
    chain=[g]
    for j in range(4):
        g=(g[:,None]@step[:,:,None]).transpose(0,2,1,3,4).reshape(len(x),q.shape[1],-1,x.shape[1])
        chain.append(g if j<depth else np.zeros_like(g))
    return np.concatenate(chain,axis=2).transpose(0,1,3,2)
def net(seed):return prev.MLP(np.random.default_rng(seed),242,16,8,1)
def read(m,x,c,y,q,d,next_view=None,depth=4):
    f=layer(x,c,y,q,d,depth)
    a=m.out(f,next_view is not None)[...,0]
    v=unit(y)
    p=np.exp(a-a.max(-1,keepdims=True))
    p/=p.sum(-1,keepdims=True)
    pred=p@v
    if next_view is not None:
        delta=(pred-unit(next_view))@v.transpose(0,2,1)
        m.learn((p*(delta-(p*delta).sum(-1,keepdims=True)))[...,None]/np.prod(p.shape[:2]))
    return pred
def train(h,seed):
    m=net(seed)
    r=np.random.default_rng(seed+100000)
    for t in range(460):read(m,*world(r,h,1024,48,train=True))
    return m.W
def exam(weights,base,h,seed,n,strict=False):
    m=net(0)
    for v,w in zip(m.W,weights):v[:]=w
    out={}
    for g in [2,3]:
        def draw(sw):return world(np.random.default_rng(seed+g),h,32,n,g,False,sw)
        x,c,y,q,d,refs,t,level=draw(False)
        a,e,z,f,j,alt,u,_=draw(True)
        assert (t!=u).all() and all(np.array_equal(v,w) for v,w in [(x,a),(c,e),(q,f),(d,j),(refs,alt)])
        def answer(v):
            values=unit(v)@unit(refs).transpose(0,2,1)
            assert np.isfinite(values).all()
            if not strict:return values.argmax(-1)
            ok=(values==values.max(-1,keepdims=True)).sum(-1)==1
            return np.where(ok,values.argmax(-1),-1)
        orig=read(m,x,c,y,q,d)
        assert np.allclose(orig[:5,:1],read(m,x[:5],c[:5],y[:5],q[:5,:1],d[:5,:1]),atol=4e-5)
        assert np.allclose(orig[:5],read(m,x[:5,::-1],c[:5,::-1],y[:5,::-1],q[:5],d[:5]),atol=4e-5)
        ok=answer(orig)==t
        twin=answer(read(m,x,c,z,q,d))==u
        ctrl=answer(read(m,x,c,np.roll(y,1,1),q,d))==t
        shorter=answer(read(m,x,c,y,q,d,depth=3))==t
        old=answer(base.read(x,c,y,q,d))==t
        for name,val in dict(acc=ok,twin=twin,both=ok&twin,ctrl=ctrl,short=shorter,old=old,clean=ok[level[:,0]==0]).items():
            out[f'g{g}_{name}']=float(val.mean())
    return out
