"""AVUL adayı. Çarpımsal bellek ve kanala özgü dinamik okuma."""
import numpy as np

T,D,R,K,H = 12,32,16,16,44
I,J = np.triu_indices(T)
U = len(I)
A = R*K

def train_mac():
    # Girdi ve ham Gram sabittir, bu iki girdiye doğru türev hesaplanmaz.
    return (2*T*D*R + 3*R*T*2*K + T*T*D + (2*U+3*A)*H
            + 3*H*(A+T+D) + 3*R*D + 2*T*D)

def init(seed):
    r = np.random.default_rng(seed)
    def w(m,n,scale=1.):
        return r.normal(0,scale/np.sqrt(m),(m,n)).astype('f')
    return [w(D,R,4.),w(T,2*K),w(U+A,H,1.35),
            np.zeros(H,'f'), w(H,A+T+D,.13),
            np.zeros(A+T+D,'f'),w(R,D,.32)]

def forward(p,x):
    P,M,F,b,G,c,V = p
    n = len(x)
    z = np.ascontiguousarray((x @ P).transpose(0,2,1).reshape(n*R,T))
    a,d = np.split(z @ M,2,axis=1)
    gram = (x @ x.swapaxes(1,2))[:,I,J]
    features = np.concatenate([gram,(a*d).reshape(n,A)],axis=1)
    h = np.tanh(features @ F + b)
    q = h @ G + c
    local = q[:,:A].reshape(n*R,K)
    mem = (a*local).sum(-1).reshape(n,R)
    y = mem @ V + (q[:,None,A:A+T] @ x)[:,0] + q[:,A+T:]
    return y,(x,z,a,d,features,h,local,mem)

def backward(p,cache,dy):
    P,M,F,b,G,c,V = p
    x,z,a,d,features,h,local,mem = cache
    n = len(x)
    dm = (dy @ V.T).reshape(n*R,1)
    dq = np.concatenate([(dm*a).reshape(n,A),
                         (x @ dy[...,None])[:,:,0],dy],axis=1)
    dh = (dq @ G.T)*(1-h*h)
    df = (dh @ F[U:].T).reshape(n*R,K)
    ds = np.concatenate([df*d+dm*local,df*a],axis=1)
    dz = (ds @ M.T).reshape(n,R,T).transpose(0,2,1)
    return [x.reshape(-1,D).T @ dz.reshape(-1,R), z.T @ ds,
            features.T @ dh, dh.sum(0), h.T @ dq, dq.sum(0), mem.T @ dy]
