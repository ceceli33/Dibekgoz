"""Tek bit ödülle öğrenilen görsel ek yol. Görev, etiket, kişi ya da seçenek anahtarı almaz."""
import numpy as np
def prob(z):
    y=np.exp(z-z.max(1,keepdims=True))
    return y/y.sum(1,keepdims=True)
class Memory:
    def __init__(self,initial,seed,unfreeze=False):
        g=np.random.default_rng(seed)
        # Bütün kartlara uygulanan aynı yol. Başlangıçta ek katkı sıfır.
        self.W=[w.copy() for w in initial]+[(g.standard_normal((24,64))*.15).astype('f'),np.zeros(64,'f'),
                np.zeros((64,32),'f'),np.zeros((64,1),'f'),np.array([-1.0],'f')]
        self.start=0 if unfreeze else 7
        self.m=[np.zeros_like(w) for w in self.W]
        self.v=[np.zeros_like(w) for w in self.W]
        self.j=0
    def visual(self,v,x):
        a,b,c,_,_,_,_,u,y,z,p,k=self.W
        vf=v.reshape(-1,24)
        xf=x.reshape(-1,24)
        old=np.tanh(vf@a+b)
        h=np.tanh(xf@u+y)
        gate=1/(1+np.exp(-np.clip(h@p+k,-50,50)))
        delta=h@z
        return (old@c+gate*delta).reshape(*v.shape[:-1],32), (old,h,gate,delta)
    def infer(self,obs):
        v,s,t,x=obs
        a,b,c,d,e,f,l=self.W[:7]
        q=np.tanh(s@d+e)
        query=q@f+t@l
        values,aux=self.visual(v,x)
        r=np.einsum('bij,bj->bi',values,query)/np.sqrt(np.float32(32))
        return r,(aux,values,query,q)
    def logits(self,obs):return self.infer(obs)[0]
    def backwards(self,obs,cache,dz):
        v,s,t,x=obs
        (old,h,g,delta),values,query,q=cache
        a,b,c,d,e,f,l,u,y,z,p,k=self.W
        dz=dz/np.sqrt(np.float32(32))
        dv=(dz[:,:,None]*query[:,None,:]).reshape(-1,32)
        df=g*dv
        dg=(dv*delta).sum(1,keepdims=True)*g*(1-g)
        dh=(df@z.T+dg@p.T)*(1-h*h)
        extra=[x.reshape(-1,24).T@dh,dh.sum(0),h.T@df,h.T@dg,dg.sum(0)]
        if self.start:return [None]*7+extra
        dq=np.einsum('bi,bij->bj',dz,values)
        dj=(dv@c.T)*(1-old*old)
        dr=(dq@f.T)*(1-q*q)
        return [v.reshape(-1,24).T@dj,dj.sum(0),old.T@dv,s.T@dr,dr.sum(0),q.T@dq,t.T@dq]+extra
    def choose(self,obs,eps):
        scores,cache=self.infer(obs)
        p=prob(scores)
        action=(eps[:,None]>(.75*p+.0625).cumsum(1)[:,:-1]).sum(1)
        return action,(p,cache)
    def update(self,obs,action,bit,state):
        assert bit.dtype==bool and bit.shape==action.shape
        p,cache=state
        row=np.arange(len(p))
        score=p[row,action]
        fac=np.where(bit,1.,-score/np.maximum(1-score,1e-6)).astype('f')
        p[row,action]-=1
        grads=self.backwards(obs,cache,p*(fac/len(p))[:,None])
        self.j+=1
        for r in range(self.start,len(self.W)):
            m,v=self.m[r],self.v[r]
            m*=.9
            m+=.1*grads[r]
            v*=.999
            v+=.001*grads[r]**2
            self.W[r]-=.003*(m/(1-.9**self.j))/(np.sqrt(v/(1-.999**self.j))+1e-8)
