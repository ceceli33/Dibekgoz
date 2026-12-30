"""Akım bölme. Yalnız eğitimden aktarılan hücreler ve algı girdileri."""
from setup7 import *
def calc(m,x,q,side,full=False):
    # İkinci katman yalnız kendi çıkışlarını üretir.
    a,b,mask=compose.build(x,q,np.zeros((len(x),2),'f'),False)
    knot,z=m['knots'],m['z']
    a=z[deep.nearest(knot,a)]
    target=z[deep.nearest(knot,b[:,:-1])]
    raw=compose.raw(a[:,:,[1,2,0]],a[:,:,[2,0,1]])
    l=compose.layer(m,raw)[0]
    group=(m['cluster']==side) if not full else np.ones(len(m['cluster']),bool)
    weights=dict(m,out=m['out'][:,group],offset=m['offset'][group])
    pred=compose.layer(weights,compose.raw(l,np.broadcast_to(a.reshape(-1,1),l.shape)))[0].reshape(len(q),a.shape[1],-1)
    # Bütün yollarda aynı hata modeli. Derslerden öğrenilmiş merkez aralığında.
    centers=deep.nearest(z,pred)
    gaps=(pred[:,:-1]-target[...,None])/.040
    loss=(-np.log((1+gaps**2/3)**-2+.00003)*mask[:,:-1,None]).sum(1)
    err=(pred[:,-1]-z[centers[:,-1]])/.055
    loss+=np.log1p(err**2)
    w=np.exp(-(loss-loss.min(1,keepdims=True))/.65)
    votes=np.zeros((len(x),len(z)))
    np.add.at(votes,(np.arange(len(x))[:,None],centers[:,-1]),w)
    best=votes.argmax(1)
    prob=votes/votes.sum(1,keepdims=True)
    v=knot[best]
    return n.unit(np.column_stack([v,np.ones_like(v)])),np.column_stack([loss.min(1),prob.max(1),np.sort(prob,1)[:,-2],np.exp(-loss.min(1)),np.log1p(w.sum(1))])
def info(x,q,y,f,base):
    a,b,mask=compose.build(x,q,np.zeros((len(x),2),'f'),False)
    w=mask[:,:-1].astype(float)
    a=np.sort(a[:,:-1],axis=-1);b=b[:,:-1]
    d=b[:,:,None]-a
    # Sıra ve kanal adlarından bağımsız deney özeti
    vx=np.concatenate((a,b[...,None],abs(d),np.tanh(4*d)),axis=2)
    mx=np.where(w[...,None]>0,vx,-1.e6).max(1)
    mn=np.where(w[...,None]>0,vx,1.e6).min(1)
    avg=(vx*w[...,None]).sum(1)/w.sum(1,keepdims=True)
    v=np.column_stack([avg,mx,mn,np.sort(compose.project(q,False)),mind.angle(y),mind.angle(base)])
    return np.column_stack([f,np.exp(np.clip(v,-6,6))])
def load(folder,name):
    global weights,accept
    weights=p.load(folder/'expert.npz');accept=p.load(folder/'accept.npz')
    return p.load(folder/(name+'.npz'))
def choose(model,x,q,y,f,base):
    return n.logits(model,info(x,q,y,f,base)).argmax(1)
def expert(side,v,x,q,y,f,base):
    candidate,tmp=calc(weights,x,q,side)
    inp=np.column_stack([tmp,np.abs(mind.angle(candidate)-mind.angle(y)),f])
    guard=n.logits(accept,inp).argmax(1)
    return np.where(guard[:,None],candidate,y)
