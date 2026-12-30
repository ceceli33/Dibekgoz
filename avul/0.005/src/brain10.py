"""Sadece algı, kendi donmuş blokları ve eğitim rastgeleliği. Sınav kodu yok."""
import numpy as np
from itertools import combinations
import relay, plastic, joint59 as joint, compact
from compose import build,forward
def err(y,t):
    return np.log1p(np.square(y-t).sum(1).astype('d')/.09**2)
def tag(s):return ''.join(map(str,s)) or '0'
def mask(x,seed,avoid=None):
    valid=np.any(x!=0,axis=-1)
    if avoid is not None:valid[np.arange(len(x)),avoid]=False
    ix=(np.random.default_rng(seed).random(valid.shape)+valid).argmax(1)
    z=x.copy();out=z[np.arange(len(x)),ix].copy();z[np.arange(len(x)),ix]=0
    return (z,out[:,:6].copy(),out[:,6:].copy()),ix
def common(blocks,d):
    x,q,y=d
    ys=np.stack([relay.predict(blocks[k],x,q) for k in (0,4,5,6)])
    gap=np.min(np.linalg.norm(ys-y,axis=2),axis=0)
    spread=np.maximum.reduce([np.linalg.norm(a-b,axis=1) for a,b in combinations(ys,2)])
    return (gap>=.15)&(spread<.15)
def alternative(blocks,x,seeds):
    part,ix=mask(x,seeds[0]);a=common(blocks,part)
    ids=np.flatnonzero(a)
    second,ix2=mask(x[ids],seeds[1],ix[ids])
    assert np.all(ix[ids]!=ix2)
    hard=ids[common(blocks,second)] if len(ids) else ids
    rng=np.random.default_rng(seeds[2]);hard=rng.permutation(hard)[:1024]
    random=rng.choice(len(x),size=len(hard),replace=False)
    def learn(rows):
        sel=np.r_[np.arange(len(x)),np.tile(rows,4)]
        # İki blok aynı başlangıç, adım ve parti dizinlerine sahip.
        return relay.fit(*(a[sel] for a in part),seed=seeds[3],batch_seed=seeds[4],
                         steps=1600,cells=6,width=20,shrink=.98,base=1.4,shape=.2,bias=.02,tune=.8)
    return learn(hard),learn(random),dict(ortak=len(ids),kalici=len(hard),tekrar=hard,rastgele=random)
def explain(p,x,q):
    # Gözlemde öğrenilmiş merkezlerle gürültüyü azalt. Ağın kendi sürekli tahmini korunur.
    a,b,m=build(x,q,np.zeros((len(q),2),'f'),False)
    def warp(z):return relay.warp(relay.soften(z,p['knots'],.99),p['curve'])[0]
    a=warp(a);b=warp(b)
    y=forward(p,a)[0]
    r=(y[:,:-1]-b[:,:-1,None])/.055
    lp=(np.log((1+r*r/3)**-2+.002)*m[:,:-1,None]).sum(1)
    ids=np.argpartition(-lp,7,axis=1)[:,:8]
    l=np.take_along_axis(lp,ids,1);ev=l.max(1)
    theta=np.arctan(relay.inverse(np.take_along_axis(y[:,-1],ids,1),p['curve']))
    w=np.exp((l-ev[:,None])/.8);w/=w.sum(1,keepdims=True)
    return theta,w,ev
def gather(blocks,ids,x,q):
    posts={}
    for j in sorted(ids):
        parts=[explain(blocks[j],x[k:k+128],q[k:k+128]) for k in range(0,len(q),128)]
        posts[j]=tuple(np.concatenate(t) for t in zip(*parts))
    return posts
def predict(blocks,active,opts,x,q):
    base=joint.prior(blocks,active,x,q)
    if all(not k for k in opts):return {():base}
    posts=gather(blocks,set((0,*active)).union(*opts),x,q)
    return {k:joint.merge(posts,base,active,k) for k in opts}
def menu(new,pair,prev):
    ids=(*new,8)
    return list(dict.fromkeys([(),*((i,) for i in ids),*combinations(ids,2),
                               *(tuple(sorted((*pair,j))) for j in ids if j not in pair),prev]))
def choose(blocks,active,new,pair,prev,x,seeds):
    fit,dev,last=np.split(x,[8192,12288])
    blocks[8],blocks[9],notes=alternative(blocks,fit,seeds)
    opts=menu(new,pair,prev)
    def losses(data,seed,options):
        (a,b,t),_=mask(data,seed)
        count=np.count_nonzero(np.any(a!=0,axis=2),axis=1)
        return {k:err(y,t) for k,y in predict(blocks,active,options,a,b).items()},count
    cost,n=losses(dev,seeds[5],opts)
    def compare(c,counts):
        out={}
        for k,v in c.items():
            z=c[()]-v
            gs=np.array([z[counts==i].mean() for i in (2,3,4)])
            assert np.isfinite(gs).all()
            out[k]=dict(gain=z.mean(),group=gs,loss=v.mean(),bad=(z<-.25).mean(),
                        ok=bool(z.mean()>=-.015 and gs.min()>=-.06))
        return out
    stats=compare(cost,n)
    # Eşleştirilmiş standart hata içinde en az ağırlıklı seçenek.
    valid=[k for k in opts if stats[k]['ok']]
    win=min(valid,key=lambda k:stats[k]['loss'])
    close=[]
    for k in valid:
        d=cost[k]-cost[win]
        if d.mean()<=.65*d.std(ddof=1)/np.sqrt(len(d))+.001:close.append(k)
    sizes={j:sum(r.nbytes for r in p.values()) for j,p in blocks.items()}
    best=min(close,key=lambda k:(sum(sizes[j] for j in k),stats[k]['loss']))
    # Son bölüm yeni bir seçim yapamaz. Önceki zorunlu bloklar daima korunur.
    checklist=list(dict.fromkeys([(),best,pair,prev,(8,),(9,)]))
    check,nd=losses(last,seeds[6],checklist)
    status=compare(check,nd)
    chosen=best if status[best]['ok'] else ()
    note=dict(**notes,sizes=sizes,leader=win,short=best,chosen=chosen,
              search={tag(k):v for k,v in stats.items()},guard={tag(k):v for k,v in status.items()})
    raw=dict(**{'s'+tag(k):v for k,v in cost.items()},**{'c'+tag(k):v for k,v in check.items()},ns=n,nc=nd)
    return note,raw
