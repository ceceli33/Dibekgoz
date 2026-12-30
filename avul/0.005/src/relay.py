"""Ortak koordinatı ve paylaşılan hücreleri örneklerden öğren.
Yalnız ders sırasında gözlenen yönler var. Kural ve ara hedef yok."""
import numpy as np
from compose import build,forward,back,dist
from compact import read
from synthesis import weights

def warp(u,c):
    a,k=c
    if abs(k)<1e-4:return u*(1+k*u/2)+a,u*u/2
    v=np.expm1(k*u)/k
    return v+a,(u*(1+k*v)-v)/k
def inverse(r,c):
    a,k=c
    if abs(k)<1e-4:return r-a
    return np.log1p(np.maximum(k*(r-a),np.float32(-.999999)))/k

def soften(x,knots,amt):
    if not amt:return x
    d=np.abs(x[...,None]-knots)
    c=knots[d.argmin(-1)]
    return x+(c-x)*amt

def fit(x,q,y,seed,steps,batch_seed=None,width=18,cells=6,batch=32,lr=.008,scale=.090,
        shape=.15,base=1.,tune=1.,bias=0.,temperature=.70,vote=.075,floor=.0007,
        top=6,shrink=0.,initial=1., prior=0.,restarts=1):
    a,b,m=build(x,q,y,False)
    vals=np.concatenate((a,b[:,:,None]),-1).astype('f')
    knots=np.zeros(0,'f')
    if shrink:
        import calibrate
        # Çıktı yönlerinden bağımsız. Yalnız eğitim sorgularından sırasız örnekler.
        knots=np.asarray(calibrate.fit(np.random.default_rng(seed).permutation(a[:,-1].ravel())),dtype='f')
        vals=soften(vals,knots,shrink)
    result=[];scores=[]
    for j in range(restarts):
        ran=np.random.default_rng(seed+103117*j)
        rng=np.random.default_rng(batch_seed if batch_seed is not None else seed+3)
        p=dict(bias=np.zeros(width,'f'),offset=np.zeros(cells,'f'),
               **{'in':ran.normal(0,.75,(2,width)).astype('f'),'out':ran.normal(0,initial/width**.5,(width,cells)).astype('f')},
               curve=np.array([base,shape],'f'))
        mom={k:np.zeros_like(v) for k,v in p.items()};var={k:v.copy() for k,v in mom.items()}
        for t in range(1,steps+1):
            i=rng.integers(len(x),size=batch);step=t/steps
            raw=vals[i];u,dk=warp(raw,p['curve'])
            z,(c1,c2)=forward(p,u[:,:,:3])
            std=scale*(1+1.4*max(0.,1-step*3))
            prob,delta=dist(z,u[:,:,3],m[i],std,True)
            dy=delta*(prob/batch)[:,None,:]
            g,dx=back(p,c2,dy.reshape(-1,cells))
            f,dl=back(p,c1,dx[:,0].reshape(-1,cells))
            inp=dx[:,1].reshape(batch,6,3,cells).sum(-1)
            dl=dl.reshape(batch,6,3,2)
            inp+=dl[:,:,[2,0,1],0]+dl[:,:,[1,2,0],1]
            d=np.concatenate((inp,-dy.sum(2,keepdims=True)),-1)
            g['curve']=np.array([d.sum(),(d*dk).sum()],'f')
            rate=lr*min(1.,.10+3*(1-step))*np.sqrt(1-.999**t)/(1-.9**t)
            for k in p:
                r=tune if k=='curve' else bias if k in ('bias','offset') else 1.
                if not r:continue
                grad=g[k]+f.get(k,0)
                mom[k]*=.9;mom[k]+=.1*grad
                var[k]*=.999;var[k]+=.001*grad*grad
                p[k]-=rate*r*mom[k]/(np.sqrt(var[k])+1e-8)
            np.clip(p['curve'][1:],-.7,.7,out=p['curve'][1:])
        # Her yeniden başlatmayı aynı eğitim dilimindeki örnek uyumuyla değerlendir.
        u=warp(vals[:1024],p['curve'])[0]
        z,_=forward(p,u[:,:,:3])
        res=((z-u[:,:,3,None])/scale)**2
        err=(2*np.log1p(res/3)*m[:1024,:,None]).sum(1)
        scores.append(float(err.min(1).mean()))
        result.append(p)
    p=result[np.argmin(scores)]
    return dict(p,scale=np.float32(scale),temperature=np.float32(temperature),vote=np.float32(vote),floor=np.float32(floor),
                top=np.int32(top),knots=knots,shrink=np.float32(shrink),prior=np.float32(prior),losses=np.array(scores,'f'))
def one(p,x,q,zero=False,uniform=False,fixorder=False,frozen=False,dense=False,inspect=False,noprior=False):
    a,b,m=build(x,q,np.zeros((len(q),2),'f'),False)
    m[:,-1]=False
    a=warp(soften(a,p['knots'],p['shrink']),p['curve'])[0]
    b=warp(soften(b,p['knots'],p['shrink']),p['curve'])[0]
    z,_=forward(p,a,zero)
    if frozen:m=m&(np.cumsum(m,axis=1)==1)
    prob=weights(p,z,b,m)
    if p['prior'] and not noprior:
        # Aynı örneklerden çıkan alternatif yolların belirsizliğini yumuşat.
        prob=(1-p['prior'])*prob+p['prior']/prob.shape[1]
    if uniform:prob[:]=1/prob.shape[1]
    if fixorder:
        prob[:,prob.shape[1]//3:]=0
        prob/=np.maximum(prob.sum(1,keepdims=True),1e-30)
    if inspect:return prob
    angles=np.arctan(inverse(z[:,-1],p['curve']))
    y=read(angles,prob,float(p['vote']),0 if dense else int(p['top']))
    norm=np.linalg.norm(y,axis=1,keepdims=True)
    np.divide(y,norm,out=y,where=norm>0); y[norm[:,0]==0]=(1,0)
    return y
def predict(p,x,q,**kw):
    return np.concatenate([one(p,x[i:i+128],q[i:i+128],**kw) for i in range(0,len(q),128)])
