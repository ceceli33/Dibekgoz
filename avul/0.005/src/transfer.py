"""Öğrenci tarafı. Yalnız ağırlıklar, gözlenen satırlar ve rastgelelik kullanılır."""
import itertools
import numpy as np
import plastic,relay
from compose import dist,forward
from synthesis import weights

def response(p,shown):
    u,m=plastic.prepare(p,shown)
    z=forward(p,u[:,:,:3])[0]
    return np.sqrt(weights(p,z,u[:,:,3],m)).astype('d')
def projection(p,shown):
    h=response(p,shown)
    mean=h.mean(0)
    h-=mean
    cov=h.T@h
    v=np.linalg.eigh(cov)[1][:,-1]
    if v[np.argmax(np.abs(v))]<0:v=-v
    z=h@v
    cuts=np.quantile(z,[1/3,2/3])
    return (mean,v,cuts),np.searchsorted(cuts,z)
def assign(p,shown,model):
    mean,v,cuts=model
    return np.searchsorted(cuts,(response(p,shown)-mean)@v)
def fuse(ys,ids):
    if not ids:return ys[0]
    z=np.stack([ys[j] for j in [0,*ids]],axis=1)
    # Yönlerin birbirini desteklemesi. Her yol kendi oyunu korur.
    d=np.square(z[:,:,None,:]-z[:,None,:,:]).sum(-1)
    w=np.exp(-.5*d/.075**2).sum(-1)
    v=(z*w[:,:,None]).sum(1)
    n=np.linalg.norm(v,axis=1,keepdims=True)
    return np.divide(v,n,out=ys[0].copy(),where=n>1.e-7)
def loss(ys,key,y,scale):
    return np.log1p(np.square(fuse(ys,key)-y).sum(1).astype('d')/float(scale)**2)
def compare(base,new,g):
    delta=base-new
    avg=float(delta.mean());se=float(delta.std(ddof=1)/len(delta)**.5)
    group=np.array([delta[g==i].mean() for i in range(3)])
    assert np.isfinite(group).all()
    return dict(kazanc=avg,se=se,alt=avg-1.96*se,grup=group,uygun=bool(avg-1.96*se>.002 and (group>0).sum()>=2 and min(group)>=-.03))
def keys(n):
    return [t for size in range(n+1) for t in itertools.combinations(range(1,n+1),size)]
def tag(key):return ''.join(map(str,key)) or '0'
def minus(key):return [tuple(j for j in key if j!=i) for i in key]
def assess(ys,y,g,s,subsets):
    raw={k:loss(ys,k,y,s) for k in subsets}
    return raw,{k:compare(raw[()],v,g) for k,v in raw.items()}
def select(stats,limit):
    valid=[k for k,d in stats.items() if len(k)<=limit and d['uygun']]
    if not valid:return ()
    key=max(valid,key=lambda k:stats[k]['alt'])
    while key:
        weaker=max(minus(key),key=lambda k:stats[k]['kazanc'])
        if stats[key]['kazanc']-stats[weaker]['kazanc']>=.002:break
        key=weaker
    return key if stats[key]['uygun'] else ()
def learn(p,visible,seeds,config):
    assert visible.shape==(32768,5,8)
    a,b,c=np.split(visible,[24576,28672])
    train,choose,confirm=[plastic.hidden(x,r) for x,r in zip((a,b,c),seeds)]
    model,labels=projection(p,train[0])
    order=np.random.default_rng(seeds[3]).permutation(3).tolist()
    g=assign(p,choose[0],model)
    blocks=[p];s=p['scale']
    held=[]
    def newblock(j):
        idx=labels!=order[j]
        assert idx.any() and (~idx).any()
        block=relay.fit(*(x[idx] for x in train),seed=seeds[4+j],steps=2000,batch_seed=seeds[7+j],**config)
        blocks.append(block);held.append(order[j])
    newblock(0);newblock(1)
    def forecast(q,part):return relay.predict(q,part[0],part[1])
    ys=[forecast(q,choose) for q in blocks]
    raw,stats=assess(ys,choose[2],g,s,keys(2))
    reasons=[not any(stats[(j,)]['uygun'] for j in [1,2]),
        any(stats[(j,)]['grup'][held[j-1]]<=0 for j in [1,2]),
        bool(min(stats[1,2]['grup'])<=0)]
    if any(reasons):
        newblock(2);ys.append(forecast(blocks[3],choose))
        raw,stats=assess(ys,choose[2],g,s,keys(3))
    # Kontrol bölümünün sonuçlarını açmadan adaylar sabitlenir.
    proposals=[select(stats,len(held)),select(stats,1),tuple(range(1,len(blocks)))]
    h=assign(p,confirm[0],model)
    last=[forecast(q,confirm) for q in blocks]
    checkkeys=sorted({(),*proposals,*(t for k in proposals[:2] for t in minus(k))})
    lr,checks=assess(last,confirm[2],h,s,checkkeys)
    def accept(k):
        return checks[k]['uygun'] and all((lr[t]-lr[k]).mean()>=.002 for t in minus(k))
    keep=[k if accept(k) else () for k in proposals[:2]]+[proposals[2]]
    return blocks,dict(disarida=held,tekrar=any(reasons),neden=reasons,
        secilen=proposals,korunan=keep,gruplar=[np.bincount(y,minlength=3) for y in (labels,g,h)],
        secim={tag(k):z for k,z in stats.items()},kontrol={tag(k):z for k,z in checks.items()},
        bayt=[sum(t.nbytes for t in u.values()) for u in blocks]),dict(merkez=model[0],yon=model[1],kesim=model[2],
        egitim=labels.astype('i1'),secim=g.astype('i1'),kontrol=h.astype('i1'),
        **{'sec'+tag(k):v for k,v in raw.items()},**{'son'+tag(k):v for k,v in lr.items()})
