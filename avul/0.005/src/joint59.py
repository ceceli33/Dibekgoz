"""Gözlenmiş satırlara uyan iç yolları aynı yön uzayında birleştir."""
import numpy as np
import relay,transfer,compact,recall,learner
from compose import build,forward
def explain(p,panel,q):
    a,b,m=build(panel,q,np.zeros((len(q),2),'f'),False)
    m[:,-1]=False
    a=relay.warp(relay.soften(a,p['knots'],p['shrink']),p['curve'])[0]
    b=relay.warp(relay.soften(b,p['knots'],p['shrink']),p['curve'])[0]
    z=forward(p,a)[0]
    e=(z[:,:-1]-b[:,:-1,None])/p['scale']
    logp=np.sum(np.log(1/(1+e*e/3)**2+p['floor'])*m[:,:-1,None],axis=1)
    ids=np.argpartition(-logp,7,axis=1)[:,:8]
    l=np.take_along_axis(logp,ids,axis=1)
    th=np.arctan(relay.inverse(np.take_along_axis(z[:,-1],ids,axis=1),p['curve']))
    evidence=l.max(1)
    w=np.exp((l-evidence[:,None])/p['temperature'])
    w/=w.sum(1,keepdims=True)
    return th,w,evidence
def gather(blocks,show,q):
    out={}
    for j,p in blocks.items():
        pieces=[explain(p,show[k:k+128],q[k:k+128]) for k in range(0,len(q),128)]
        out[j]=tuple(np.concatenate(t) for t in zip(*pieces))
    return out
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-12)
def prior(blocks,active,show,q):
    return transfer.fuse({i:relay.predict(blocks[i],show,q) for i in (0,*active)},active)
def merge(post,base,active,addons):
    if not addons:return base
    main=(0,*active);keys=main+tuple(addons)
    # Önceki bütün etkin yolları tek toplam öncül kütlesiyle koru.
    scores=np.stack([post[j][2] for j in keys],1)
    weights=np.exp(np.maximum(-24.,scores-scores.max(1,keepdims=True)))
    weights[:,:len(main)]/=len(main)
    weights/=weights.sum(1,keepdims=True)
    a=np.concatenate([post[j][0] for j in keys]+[np.arctan2(base[:,:1],base[:,1:])],1)
    w=np.concatenate([post[j][1]*weights[:,k:k+1]*(.75 if j in main else 1.) for k,j in enumerate(keys)]+[.25*weights[:,:len(main)].sum(1,keepdims=True)],1)
    return unit(compact.read(a,w,.075,10))
def multi(blocks,active,choices,show,q):
    base=prior(blocks,active,show,q)
    ids=sorted(set((0,*active)).union(*choices))
    if all(not k for k in choices):return {():base}
    posts=gather({i:blocks[i] for i in ids},show,q)
    return {k:merge(posts,base,active,k) for k in choices}
class Network(learner.Learner):
    def __init__(self,cfg,blocks,active,chosen):
        super().__init__(cfg,blocks)
        self.active=active
        self.chosen=chosen
        self.head=self.vote
    def vote(self,blocks,x,q):
        return multi(blocks,self.active,[self.chosen],x,q)[self.chosen]
    def answers(self,inputs,choices):
        h,e,c,q=inputs
        z=recall.reduce(e,c,h.reshape(*h.shape[:2],-1),self.mode).reshape(-1,5,8)
        return multi(self.params,self.active,choices,z,q)
