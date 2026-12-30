"""AVUL 0.003 · öğrenilen benzerlik çizgeleri boyunca ağırlık aktarımı."""
import numpy as np

T,D,H,R,M = 12,32,3,8,69
I,J = np.triu_indices(T)
U = len(I)


def train_mac():
    # Sabit girdinin ve ilk Gram matrisinin türevi gerekli değildir.
    return (2*T*D*H*R + 2*H*T*T*R + T*T*D
            + (3*H+2)*U*M + 3*M*(H*T+D)
            + 6*H*T*T + 2*H*T*D + 3*H*D*D)


def init(seed):
    r = np.random.default_rng(seed)
    def w(shape, scale):
        return r.normal(0,scale,shape).astype('f')
    return [w((D,H*R),R**-.5),
            w(((H+1)*U,M),1.2/np.sqrt((H+1)*U)), np.zeros(M,'f'),
            w((M,H*T+D),.2/np.sqrt(M)),np.zeros(H*T+D,'f'),
            w((H,T,T),.13/np.sqrt(T)),w((H*D,D),.8/np.sqrt(D))]


def forward(p,x):
    proj,a,b,c,d,edge,v = p
    n = len(x)
    z = (x @ proj).reshape(n,T,H,R).transpose(0,2,1,3)
    s = z @ z.swapaxes(-1,-2)
    raw = (x @ x.swapaxes(1,2))[:,I,J]
    f = np.concatenate((raw,s[:,:,I,J].reshape(n,H*U)),axis=1)
    h = np.tanh(f @ a + b)
    q = h @ c + d
    # İlk okuma katsayılarını her çizgede benzer düğümlere yay.
    w = q[:,:H*T].reshape(n,H,1,T)
    u = w @ s
    beta = (w + u @ edge).reshape(n,H,T)
    o = (beta @ x).reshape(n,H*D)
    return o @ v + q[:,H*T:], (x,z,s,f,h,w,u,o)


def backward(p,cache,dy):
    proj,a,b,c,d,edge,v = p
    x,z,s,f,h,w,u,o = cache
    n = len(x)
    do = (dy @ v.T).reshape(n,H,D)
    dbeta = (do @ x.swapaxes(1,2)).reshape(n,H,1,T)
    du = dbeta @ edge.swapaxes(-1,-2)
    de = (u.swapaxes(-1,-2) @ dbeta).sum(0)
    dw = dbeta + du @ s.swapaxes(-1,-2)
    ds = w.swapaxes(-1,-2) @ du
    dq = np.concatenate((dw.reshape(n,H*T),dy),axis=1)
    dh = (dq @ c.T)*(1-h*h)
    ds[:,:,I,J] += (dh @ a[U:].T).reshape(n,H,U)
    dz = (ds + ds.swapaxes(-1,-2)) @ z
    dp = x.reshape(-1,D).T @ dz.transpose(0,2,1,3).reshape(n*T,H*R)
    return [dp,f.T @ dh,dh.sum(0),h.T @ dq,dq.sum(0),de,o.T @ dy]
