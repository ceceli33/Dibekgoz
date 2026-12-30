"""Birden çok öğrenilmiş görsel uzayda komşuluk ve bağ aktarımı."""
import numpy as np

T, D, K, R, H = 12, 32, 4, 5, 51
I, J = np.triu_indices(T)
U = len(I)
Q = (1 + 2*K)*T


def init(seed):
    rng = np.random.default_rng(seed)
    def w(m, n, scale):
        return rng.normal(0, scale/np.sqrt(m), (m, n)).astype('f')
    return [w(D, K*R, 1.), w((K+1)*U,H,1.25), np.zeros(H,'f'),
            w(H,Q,.19), np.zeros(Q,'f'), w(T,K*T,.35).reshape(T,K,T).transpose(1,0,2).copy(),
            w(K*D,D,.88)]


def train_mac():
    return (2*T*D*K*R + 2*K*T*T*R + T*T*D +
            H*(2*U + 3*K*U + 3*Q) + 6*K*T*T + 2*(K+1)*T*D + 3*K*D*D)


def forward(p,x):
    P,F,b,G,c,M,V = p
    n = len(x)
    z = (x @ P).reshape(n,T,K,R).transpose(0,2,1,3)
    inv = 1/np.sqrt((z*z).sum(-1,keepdims=True)+.001)
    u = z*inv
    graph = u @ u.swapaxes(-1,-2)
    raw = (x @ x.swapaxes(-1,-2))[:,I,J]
    f = np.concatenate([raw,graph[:,:,I,J].reshape(n,K*U)],1)
    h = np.tanh(f @ F + b)
    q = h @ G + c
    a,d = q[:,T:].reshape(n,2,K,1,T).transpose(1,0,2,3,4)
    # Sorguyu komşulara yay, sonra her uzayın öğrendiği konum ilişkisini uygula.
    near = d @ graph
    addr = (a + near @ M)[:,:,0]
    r = (addr @ x).reshape(n,K*D)
    y = (q[:,None,:T] @ x)[:,0] + r @ V
    return y,(x,u,inv,graph,f,h,d,near,r)


def backward(p,cache,dy):
    P,F,b,G,c,M,V = p
    x,u,inv,graph,f,h,d,near,r = cache
    n = len(x)
    xt = x.swapaxes(-1,-2)
    da = ((dy @ V.T).reshape(n,K,D) @ xt)[:,:,None]
    dm = (near.swapaxes(-1,-2) @ da).sum(axis=0)
    dnear = da @ M.swapaxes(-1,-2)
    dd = dnear @ graph.swapaxes(-1,-2)
    dg = d.swapaxes(-1,-2) @ dnear
    dq = np.concatenate([(dy[:,None] @ xt)[:,0],da.reshape(n,K*T),dd.reshape(n,K*T)],1)
    dh = (dq @ G.T)*(1-h*h)
    dg[:,:,I,J] += (dh @ F[U:].T).reshape(n,K,U)
    du = (dg + dg.swapaxes(-1,-2)) @ u
    dz = (du - u*(du*u).sum(-1,keepdims=True))*inv
    dp = x.reshape(n*T,D).T @ dz.transpose(0,2,1,3).reshape(n*T,K*R)
    return [dp,f.T @ dh,dh.sum(0),h.T @ dq,dq.sum(0),dm,r.T @ dy]
