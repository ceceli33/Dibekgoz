"""İlk Öğrenci, 01B REV3. Eğitim, eğitim sonrası sabitleme ve sınav."""
from alan import *

from concurrent.futures import ProcessPoolExecutor
import time
class Adam:
    def __init__(self,net,rate=.003,static=False):
        self.net=net
        self.m=[np.zeros_like(w) for w in net.W]
        self.v=[np.zeros_like(w) for w in net.W]
        self.rate,self.static,self.j=rate,static,0
    def update(self,x,p,a,bit):
        row=np.arange(len(a))
        score=p[row,a]
        fac=np.where(bit,1.,-score/np.maximum(1-score,1.e-6)).astype('f')
        p[row,a]-=1
        grad=self.net.grad(x,p*(fac/len(a))[:,None])
        self.j+=1
        for t,(w,u,v,g) in enumerate(zip(self.net.W,self.m,self.v,grad)):
            if self.static and t in (2,3,4):continue
            u*=.9
            u+=.1*g
            v*=.999
            v+=.001*g*g
            w-=self.rate*(u/(1-.9**self.j))/(np.sqrt(v/(1-.999**self.j))+1e-8)
def choice(log,eps):
    p=np.exp(log-log.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    a=(eps[:,None]>(.75*p+.0625).cumsum(1)[:,:-1]).sum(1)
    return a,p
def run(opt,x,goal,eps,fake=None):
    # Öğrencinin seçimi hedeften önce alınır. Eğitim arayüzüne tek bit geçer.
    a,p=choice(opt.net.logits(x),eps)
    bit=a==goal if fake is None else fake
    opt.update(x,p,a,bit)
    return (2*a+bit).astype('u1')
def flat(net):return np.concatenate([w.ravel() for w in net.W])
def train(job):
    i,arm,path=job
    assert arm=="W"
    raw=bank(i,False)[int(arm=='H')]
    c,h,s,y,_=scene(i,'train')
    z=raw[c,h,s]
    avg,scale=fit_scale(z,arm)
    x=(z-avg)@scale
    del z
    g=np.random.default_rng(5410001+i)
    eps=g.random(len(y))
    wrong=np.random.default_rng(5510001+i).random(len(y))<.25
    net=model(i,arm)
    opt=Adam(net,static=arm=='C')
    store={'avg':avg,'scale':scale}
    seq=[]
    start=time.process_time()
    for j in range(960):
        sl=slice(64*j,64*(j+1))
        seq.append(run(opt,x[sl],y[sl],eps[sl],wrong[sl] if arm in 'RZ' else None))
        if arm in 'NF' and j+1 in [320,640]:store['w'+str(j+1)]=flat(net)
    secs=time.process_time()-start
    store['trace']=np.concatenate(seq)
    store['w']=flat(net)
    assert np.isfinite(store['w']).all()
    np.savez_compressed(path/(arm+'.npz'),**store)
    return i,arm,round(secs,5)
