from env import *
import neuron as n
from concurrent.futures import ProcessPoolExecutor
def sources(i,s):
    # Asıl sınavlardan hiçbir kayıt veya saklı işlem yok.
    z=p.data()
    x,q,y=p.world.training(z,73620401000+i,6400,.15)
    return x,q,y
def features(net,x,q,t):
    y,f,base=n.first(net,x,q)
    ans,z=n.expand(net,x,q,y,f,base)
    kg=net[-1]['knots']
    hit=(n.pos(ans.reshape(-1,2),kg).reshape(len(q),3)==n.pos(t,kg)[:,None])
    dev=np.linalg.norm(ans-t[:,None,:],axis=2)
    return dict(f=f,z=z,hit=hit,dev=dev)
def run(item):
    i,s=item
    x,q,y=sources(i,s)
    samples=features(net(s),x,q,y)
    assert all(np.isfinite(a).all() for a in samples.values())
    np.savez(D/f'cache/{s}.npz',**samples)
    return s,samples['hit'].mean(0)
if __name__=='__main__':
    (D/'cache').mkdir()
    with ProcessPoolExecutor(6) as ex:
        for j,rec in enumerate(ex.map(run,enumerate(p.JOBS))):print(j+1,*rec,flush=True)
