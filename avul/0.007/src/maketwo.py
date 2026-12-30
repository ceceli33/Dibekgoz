from setup7 import *
from sense2 import ready
from compact7 import calc,info
from functools import lru_cache
import shutil
@lru_cache(1)
def bank():return np.load(S/'data2/view.npy')
def one(args):
    i,s=args
    m=p.load(S/'data2/brain.npz')
    x,q,t=p.world.training(bank(),73620401000+i,6400,.15)
    d=p.load(S/f'data1/{i}.npz')
    # frozen first signal indices in info() are the first 27 features, the last two are exp(angle).
    ang=np.log(d['u'][:,-2:].astype('d'))
    y=np.stack([np.sin(ang[:,0]),np.cos(ang[:,0])],1)
    b=np.stack([np.sin(ang[:,1]),np.cos(ang[:,1])],1)
    f=d['u'][:,:27].astype('d')
    tar=n.pos(t,m['knots'])
    out=[calc(m,x,q,j)for j in (0,1)]
    hits=np.column_stack([n.pos(a,m['knots'])==tar for a,b1 in out])
    meta=np.stack([np.column_stack([b1,np.abs(mind.angle(a)-mind.angle(y)),f])for a,b1 in out],1)
    np.savez(S/f'data2/{i}.npz',u=info(x,q,y,f,b).astype('f'),hits=hits,on=d['on'],first=(n.pos(y,m['knots'])==tar),meta=meta.astype('f'))
    return i
if __name__=='__main__':
    (S/'data2').mkdir()
    shutil.copyfile(S/'aux2/expert.npz',S/'data2/brain.npz')
    np.save(S/'data2/view.npy',ready(S/'aux2',0))
    with ProcessPoolExecutor(5) as ex:
        for i in ex.map(one,enumerate(p.JOBS)):
            if i%10==0:print(i,flush=True)
