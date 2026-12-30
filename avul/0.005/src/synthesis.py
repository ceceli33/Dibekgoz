"""Paylaşımlı hücreler, tahmin dağılımı ve yol güveni. Ölçek ve güven globaldir."""
import numpy as np
from compose import fit as learn,forward,build,dist

def fit(x,q,y,seed,steps,batch_seed=None,cells=7,width=16,batch=40,lr=.009,scale=.09,temperature=1.,vote=0.,floor=0.):
    p=learn(x,q,y,seed,steps,batch_seed=batch_seed,cells=cells,width=width,batch=batch,lr=lr,scale=scale)
    return dict(p,temperature=np.float32(temperature),vote=np.float32(vote),floor=np.float32(floor))
def weights(p,z,b,m):
    s=float(p['scale'])
    if float(p['floor'])==0 and float(p['temperature'])==1:
        return dist(z,b,m,s,True)[0]
    base=1/(1+((z-b[:,:,None])/s)**2/3)**2
    logp=np.sum(np.log(base+p['floor']+1e-16)*m[:,:,None],axis=1)/p['temperature']
    w=np.exp(logp-logp.max(1,keepdims=True))
    return w/w.sum(1,keepdims=True)
def read(r,prob,band):
    if band>0:
        # Her yolun yakınındaki olasılık yoğunluğunu kestir ve en yoğun
        # bölgeyi yinelemeli olarak ortala. Yalnız ağın kendi tahminleri.
        kernel=np.square((r[:,:,None]-r[:,None,:])/band)
        np.exp(-.5*kernel,out=kernel)
        mass=(kernel@prob[:,:,None])[:,:,0]
        est=r[np.arange(len(r)),mass.argmax(1)][:,None]
        for _ in range(2):
            post=prob*np.exp(-.5*((r-est)/band)**2)
            est=(r*post).sum(1,keepdims=True)/np.maximum(post.sum(1,keepdims=True),1e-16)
        return np.concatenate((np.sin(est),np.cos(est)),axis=1)
    return np.stack(((prob*np.sin(r)).sum(1),(prob*np.cos(r)).sum(1)),1)
def predict(p,x,q,zero=False,uniform=False):
    y=np.zeros((len(q),2),'f')
    a,b,m=build(x,q,y,False)
    m[:,-1]=False
    for start in range(0,len(y),128):
        sl=slice(start,start+128);z,_=forward(p,a[sl],zero)
        prob=weights(p,z,b[sl],m[sl])
        if uniform:prob[:]=1/prob.shape[1]
        y[sl]=read(np.arctan(z[:,-1]),prob,float(p['vote']))
    norm=np.linalg.norm(y,axis=1,keepdims=True);np.divide(y,norm,out=y,where=norm>0)
    y[norm[:,0]==0]=(1,0)
    return y
