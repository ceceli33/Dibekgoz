"""Tek öğrenci ve tek aday için gözlenen duyulardan değer öğrenimi.
Burada görev üreticisi, sınav veya adayın eski kararı yoktur."""
import numpy as np
from relay import predict
from plastic import hidden
def response(p,x,q):
    y=predict(p,x,q).astype('d')
    prob=predict(p,x,q,inspect=True).astype('d')
    entropy=-(prob*np.log(np.maximum(prob,1.e-30))).sum(1)/np.log(prob.shape[1])
    peaks=np.partition(prob,-2,axis=1)[:,-2:]
    return y,np.column_stack([entropy,peaks[:,1],peaks[:,1]-peaks[:,0],np.square(prob).sum(1)])
def observe(p,t,x,q):
    # Sorgu, gözlenmiş bir satırın ilk üç duyusal yönüdür. Sonuç gizli.
    a,qa=response(p,x,q); b,qb=response(t,x,q)
    gap=np.linalg.norm(a-b,axis=1)/float(p['scale'])
    h=1-np.exp(-.5*gap**2)
    m=np.count_nonzero(np.any(x!=0,axis=2),axis=1)
    phi=np.column_stack([h,np.log1p(gap),m,qa,qb,(qb-qa)*h[:,None],m*h])
    return phi,a,b
def revealed(p,a,b,target):
    # Doygun hata farkı. Gerçek gözlem yöne ne kadar yakın?
    def loss(y):return 1-np.exp(-.5*np.square((y-target)/float(p['scale'])).sum(1))
    return loss(a)-loss(b)
def estimate(phi,u):
    avg=phi.mean(0);sd=np.maximum(phi.std(0),1.e-6)
    z=(phi-avg)/sd
    coef=np.linalg.solve(z.T@z+64*np.eye(z.shape[1]),z.T@(u-u.mean()))
    return dict(mean=avg,scale=sd,coef=coef,offset=np.float64(u.mean()))
def apply(est,phi):
    return np.clip((phi-est['mean'])/est['scale']@est['coef']+est['offset'],-1,1)
def fit(p,t,x,prng):
    visible,q,y=hidden(x,prng); phi,a,b=observe(p,t,visible,q)
    u=revealed(p,a,b,y); assert len(u)==8192
    est=estimate(phi[:6144],u[:6144])
    forecast=apply(est,phi[6144:])
    reg=np.mean((u[6144:]-forecast)**2)
    simple=np.mean((u[6144:]-est['offset'])**2)
    est['learned']=np.array(reg<simple)
    return est,dict(ort=est['offset'],hata_ort=simple,hata_model=reg,model=bool(est['learned'])),(phi,u)
def decide(means):
    return bool(np.mean(means)>0 and (np.asarray(means)>0).sum()>=2)
def rehearse(p,t,est,conditions):
    forecasts=[];future=[]
    for x,rng in conditions:
        shown,q,y=hidden(x,rng)
        phi,a,b=observe(p,t,shown,q)
        future.append((phi,a,b,y))
        forecasts.append(apply(est,phi))
    curve=np.stack(forecasts)
    base=np.full_like(curve,est['offset'])
    pred=curve if est['learned'] else base
    decision=decide(pred.mean(1))
    trace=dict(kabul=decision,sade=decide(base.mean(1)),dogrusal=decide(curve.mean(1)),
        ongoru=pred.mean(1),model_ongoru=curve.mean(1))
    return trace, (curve,base,pred,future)
def audit_after(p,pending):
    curve,base,pred,future=pending
    out=np.stack([revealed(p,a,b,y) for _,a,b,y in future])
    return dict(gercek=out.mean(1),hata_ort=np.square(base-out).mean(),hata_model=np.square(curve-out).mean(),
        hata_secilen=np.square(pred-out).mean()),dict(prova=np.stack([d[0] for d in future]),deger=out)
