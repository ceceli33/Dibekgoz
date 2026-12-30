"""AVUL adayı. Her panoda kısa ömürlü dört çağrışım belleği kurar."""
import numpy as np

T,D,H,R,L=12,32,4,8,69
I,J=np.triu_indices(T)
U=len(I)
S=H*T
K=H*R
C=S+K+T+D

def train_mac():
    # X ve girdi benzerlikleri sabit. İçteki matrislerin her iki çarpanı öğrenilebilir.
    return (T*T*D+2*T*D*K+3*H*T*T*R+2*H*R*T*D
            +2*U*L+3*L*C+3*H*T*R+3*H*R*D
            +3*(H-1)*D*D+2*T*D)

def init(seed):
    g=np.random.default_rng(seed)
    def w(a,b,s):
        return g.normal(0,s/np.sqrt(a),(a,b)).astype('f')
    return [w(D,K,2.5),g.normal(0,.8/np.sqrt(T),(H,T,T)).astype('f'),
            w(U,L,1.45),np.zeros(L,'f'),w(L,C,.22),np.zeros(C,'f'),
            w((H-1)*D,D,.75)]

def forward(p,x):
    P,A,F,b,G,c,V=p
    n=len(x)
    z=np.tanh(x @ P).reshape(n,T,H,R).transpose(0,2,1,3)
    # Öğrenilmiş konum karışımıyla adres ve içerik bağlarını yaz.
    key=A @ z
    memory=key.swapaxes(-2,-1) @ x[:,None]
    gram=(x @ x.swapaxes(1,2))[:,I,J]
    h=np.tanh(gram @ F+b)
    u=h @ G+c
    alpha=u[:,:S].reshape(n,H,1,T)
    query=(alpha @ z)+u[:,S:S+K].reshape(n,H,1,R)
    recalled=(query @ memory).reshape(n,H,D)
    rem=recalled[:,1:].reshape(n,-1)
    direct=(u[:,None,S+K:S+K+T] @ x)[:,0]
    y=recalled[:,0]+rem @ V+direct+u[:,-D:]
    return y,(x,z,memory,gram,h,alpha,query,rem)

def backward(p,cache,dy):
    P,A,F,b,G,c,V=p
    x,z,memory,gram,h,alpha,query,rem=cache
    n=len(x)
    dr=np.concatenate([dy,dy @ V.T],axis=1).reshape(n,H,1,D)
    dq=dr @ memory.swapaxes(-2,-1)
    dm=query.swapaxes(-2,-1) @ dr
    dkey=x[:,None] @ dm.swapaxes(-2,-1)
    dA=(dkey @ z.swapaxes(-2,-1)).sum(0)
    dz=A.swapaxes(-2,-1) @ dkey+alpha.swapaxes(-2,-1) @ dq
    dz*=1-z*z
    dP=x.reshape(-1,D).T @ dz.transpose(0,2,1,3).reshape(-1,K)
    dalpha=(dq @ z.swapaxes(-2,-1)).reshape(n,S)
    du=np.concatenate((dalpha,dq.reshape(n,K),(x @ dy[...,None])[:,:,0],dy),axis=1)
    dh=(du @ G.T)*(1-h*h)
    return [dP,dA,gram.T @ dh,dh.sum(0),h.T @ du,du.sum(0),rem.T @ dy]
