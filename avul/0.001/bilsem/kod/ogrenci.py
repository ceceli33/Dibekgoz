"""Öğrenciye yalnız duyusal paketler, yazı simgesi ve seçtiği kartın puanı ulaşır."""
import numpy as np
from duyu import decode_batch

def unpack(packet,token,bits):
    assert packet.shape==(len(token),4,7*bits) and packet.dtype==np.uint8
    x=decode_batch(packet.reshape(-1,7*bits),bits).reshape(-1,4,56)
    assert np.all(x[:,:,24:]==x[:,:1,24:])
    return x[:,:,:24].copy(),x[:,0,24:].copy(),np.eye(4,dtype='f')[token]

def stats(obs):
    v,s,t=obs
    out=[]
    for x in (v[:1024].reshape(-1,24),s[:1024]):
        out.extend([x.mean(0),np.maximum(x.std(0),.1)])
    return out

def scale(obs,f):
    v,s,t=obs
    return (v-f[0])/f[1],(s-f[2])/f[3],t

def softmax(z):
    q=np.exp(z-z.max(1,keepdims=True))
    return q/q.sum(1,keepdims=True)

class Student:
    def __init__(self,seed,linear=False):
        g=np.random.default_rng(seed)
        def w(a,b):
            return (g.standard_normal((a,b))*(2/(a+b))**.5).astype('f')
        self.linear=linear
        self.W=([w(36,24)] if linear else [w(24,64),np.zeros(64,'f'),w(64,32),w(32,64),np.zeros(64,'f'),w(64,32),w(4,32)])
        self.m=[np.zeros_like(x) for x in self.W]
        self.v=[np.zeros_like(x) for x in self.W]
        self.k=0

    def logits(self,obs):
        v,s,t=obs
        if self.linear:
            q=np.concatenate([s,t],1)@self.W[0]
            return np.einsum('bij,bj->bi',v,q)/5
        a,b,c,d,e,f,h=self.W
        j=np.tanh(v.reshape(-1,24)@a+b)
        r=np.tanh(s@d+e)
        features=(j@c).reshape(-1,4,32)
        query=r@f+t@h
        return np.einsum('bij,bj->bi',features,query)/np.sqrt(np.float32(32))

    def choose(self,obs,noise):
        p=softmax(self.logits(obs))
        p=.75*p+.25/p.shape[1]
        return (noise[:,None]>p.cumsum(1)[:,:-1]).sum(1)

    def grad(self,obs,action,bit):
        v,s,t=obs
        p=softmax(self.logits(obs))
        prob=p[np.arange(len(p)),action]
        # d BCE(p[seçim], doğru) / d logits. Başarısızlıkta gerçek yanıt gizli.
        fac=np.where(bit==1,1.,-prob/np.maximum(1.-prob,1e-6)).astype('f')
        p[np.arange(len(p)),action]-=1.
        dz=p*(fac/len(p))[:,None]
        if self.linear:
            return [np.concatenate([s,t],1).T@np.einsum('bi,bij->bj',dz,v)/5]
        a,b,c,d,e,f,h=self.W
        x=v.reshape(-1,24)
        j=np.tanh(x@a+b)
        r=np.tanh(s@d+e)
        dz/=np.sqrt(np.float32(32))
        dv=(dz[:,:,None]*(r@f+t@h)[:,None,:]).reshape(-1,32)
        dq=np.einsum('bi,bij->bj',dz,(j@c).reshape(-1,4,32))
        dj=(dv@c.T)*(1-j*j)
        dr=(dq@f.T)*(1-r*r)
        return [x.T@dj,dj.sum(0),j.T@dv,s.T@dr,dr.sum(0),r.T@dq,t.T@dq]

    def update(self,obs,action,bit):
        assert bit.shape==(len(action),) and bit.dtype==np.bool_
        gradients=self.grad(obs,action,bit)
        self.k+=1
        for u,m,v,g in zip(self.W,self.m,self.v,gradients):
            m*=.9
            m+=.1*g
            v*=.999
            v+=.001*g*g
            u-=.003*(m/(1-.9**self.k))/(np.sqrt(v/(1-.999**self.k))+1e-8)

def part(obs,sl):
    return tuple(x[sl] for x in obs)
