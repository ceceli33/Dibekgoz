"""REV9 B. Her yöntemin açık kanıtla uyumu ve gelecekteki duyumun yönü."""
import numpy as np
import guven9 as a
METHODS=a.METHODS
_F=np.float32

def _future(r,h,n,d,b):
    """Eski eğitim bankasıyla serbest ve birebir eşlemelerin karışımı.
    Aşağıda üretilen tek çıktı duyusal geçmiş, ipucu ve bozulabilen gelecek.
    """
    cells=r.random((b,16)).argsort(1)
    rows=np.arange(b)[:,None]
    nval=max(4,n)
    signs=cells[:,:6]
    values=cells[:,6:6+nval]
    levels=np.where(r.random((b,1))<.5,n,r.integers(1,n+1,(b,1)))
    assignment=r.random((b,n)).argsort(1)%levels
    past=np.concatenate([np.tile(np.arange(n),(b,1)),r.integers(n,size=(b,12-n))],axis=1)
    past=past[rows,r.random((b,12)).argsort(1)]
    future=r.integers(0,n,(b,4))
    rate=r.uniform(.10,.35,(b,1))
    def view(table,indices):
        return h[table[rows,indices]*1024+r.integers(0,1024,indices.shape)]
    def query(c):
        if not d:return view(signs,c)
        span=(n+1)//2
        return a._unit(view(signs,c//span))+a._unit(view(signs,2+c%span))
    def see(c):
        bad=(r.random(c.shape)<rate)*r.integers(1,nval,c.shape)
        return view(values,(assignment[rows,c]+bad)%nval)
    return query(past),see(past),query(future),see(future)

def _structure(k,v):
    """İki açık alanın yumuşak yoğunluğu. Rol, grup veya sınıf sayısı yok."""
    x,y=map(a._unit,(k,v))
    kk=x@x.transpose(0,2,1)
    vv=y@y.transpose(0,2,1)
    eye=np.eye(12,dtype=_F)[None]
    feat=[]
    for tau in (5.,14.):
        p,u=[np.exp(tau*(z-1)) for z in (kk,vv)]
        # Her gözlemden gözlem ağırlıklı toplamlar, çok tekrara daha az pay.
        part=[]
        for t in (p,u,p*u):
            mass=t.sum(-1)
            part.append((1./mass).sum(1))
            part.append(((t-eye).max(-1)).mean(1))
        feat.extend(part)
        feat.append(part[0]-part[2])
        feat.append(part[1]-part[3])
        feat.append(part[0]-part[4])
        feat.append(part[2]-part[4])
    return np.stack(feat,axis=1)

def _views(k,v,f,summary,y,raw,net):
    feat,vals=a._gate_inputs(f,summary,y,raw,a._content(net,f,y))
    support=np.einsum('btjd,brd->btjr',vals,y)
    extra=[np.broadcast_to(_structure(k,v)[:,None],(*f.shape[:2],20))]
    for j,tau in [(2,4.),(6,16.)]:
        src=f[:,:,None,:,j]
        dst=np.exp((support-1.)*tau)
        same=src*dst
        extra.extend([same.sum(-1),same.max(-1),dst.sum(-1),
                      ((1-src)*dst).max(-1)])
    return np.concatenate([feat,*extra],axis=-1),vals

def _gate(r,feat,v,z):
    d=feat.shape[-1]
    def weight(n,j):return (r.standard_normal((n,j))/np.sqrt(n)).astype(_F)
    mean=feat.mean(0,dtype='d').astype(_F)
    scale=np.sqrt(feat.var(0,dtype='d')+.001).astype(_F)
    zeros=lambda n:np.zeros(n,_F)
    params=[weight(d,32),zeros(32),weight(32,16),zeros(16),weight(16,4),zeros(4)]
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

def train(i,h,old,S,seed):
    from deneyim8 import episode
    r=np.random.default_rng(seed)
    def fit_piece(batch,net=None):
        xs=[];ys=[];zs=[]
        for n in range(1,7):
            for dual in (0,1):
                if net is None:k,v,q,z=episode(r,h,1024,batch,n,dual,False,True)
                else:k,v,q,z=_future(r,h,n,dual,batch)
                f,summary,y,raw=a._observe(k,v,q,old,S)
                if net is None:
                    x=f.reshape(-1,f.shape[-1])
                    src=np.repeat(y,z.shape[1],axis=0)
                else:
                    features,vals=_views(k,v,f,summary,y,raw,net)
                    x=features.reshape(-1,features.shape[-1])
                    src=vals.reshape(-1,4,32)
                xs.append(x);ys.append(src);zs.append(a._unit(z).reshape(-1,32))
        args=[r,np.concatenate(xs),np.concatenate(ys),np.concatenate(zs)]
        return a._fit(*args,False) if net is None else _gate(*args)
    first=fit_piece(768)
    return first+fit_piece(768,first)

def infer(params,k,v,q,old,S):
    f,summary,y,raw=a._observe(k,v,q,old,S)
    feat,vals=_views(k,v,f,summary,y,raw,params[:8])
    trust=a._soft(a._mlp(params[8:],feat.reshape(-1,feat.shape[-1])).reshape(*q.shape[:2],4))
    return (trust[...,None]*vals).sum(2),trust,vals
