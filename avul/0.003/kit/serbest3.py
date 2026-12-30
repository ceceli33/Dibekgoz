"""Altı öğrenilmiş uzayda içeriğe bağlı üçlü etkileşimle görsel tahmin."""
import numpy as np

T,D,H,R,J=12,32,6,4,32
I,K=np.triu_indices(T)
U=len(I)
Q=T+H*4*T+D

def init(seed):
    r=np.random.default_rng(seed)
    def mat(m,n,s):
        return r.normal(0,s/np.sqrt(m),(m,n)).astype('f')
    return [mat(D,H*R,3.7),mat((H+1)*U,J,1.),np.zeros(J,'f'),
            mat(J,Q,.19),np.zeros(Q,'f'),mat(H*R,D,.40)]

def train_mac():
    return (2*T*D*H*R+2*T*T*H*R+T*T*D+(3*H+2)*U*J+
            3*J*Q+2*T*D+3*H*4*T*R+3*H*R*D)

def forward(p,x):
    P,F,a,G,b,V=p
    n=len(x)
    z=np.tanh(x@P).reshape(n,T,H,R).transpose(0,2,1,3)
    s=z@z.swapaxes(-1,-2)
    raw=(x@x.swapaxes(1,2))[:,I,K]
    f=np.concatenate((raw,s[:,:,I,K].reshape(n,-1)),axis=1)
    h=np.tanh(f@F+a)
    q=h@G+b
    # Her baş, gözlemlerden dört bileşim öğrenir. İki bileşim üçüncüye
    # yön ve genlik verir. Konumlara önceden herhangi bir rol atanmaz.
    g=q[:,T:-D].reshape(n,H,4,T)
    v=g@z
    u=np.tanh(v[:,:,1:3,:])
    o=(v[:,:,0]+u[:,:,0]*u[:,:,1]*v[:,:,3]).reshape(n,H*R)
    y=(q[:,None,:T]@x)[:,0]+o@V+q[:,-D:]
    return y,(x,z,f,h,g,v,u,o)

def backward(p,cache,dy):
    P,F,a,G,b,V=p
    x,z,f,h,g,v,u,o=cache
    n=len(x)
    r=(dy@V.T).reshape(n,H,R)
    u1,u2=u[:,:,0],u[:,:,1]
    rv=r*v[:,:,3]
    dv=np.stack([r,rv*u2*(1-u1*u1),rv*u1*(1-u2*u2),r*u1*u2],axis=2)
    dg=dv@z.swapaxes(-1,-2)
    dz=g.swapaxes(-1,-2)@dv
    dq=np.concatenate(((x@dy[...,None])[...,0],dg.reshape(n,-1),dy),axis=1)
    dh=(dq@G.T)*(1-h*h)
    ds=np.zeros((n,H,T,T),dtype=dy.dtype)
    ds[:,:,I,K]=(dh@F[U:].T).reshape(n,H,U)
    dz+=(ds+ds.swapaxes(-1,-2))@z
    dp=x.reshape(-1,D).T@((1-z*z)*dz).transpose(0,2,1,3).reshape(-1,H*R)
    return [dp,f.T@dh,dh.sum(0),h.T@dq,dq.sum(0),o.T@dy]
