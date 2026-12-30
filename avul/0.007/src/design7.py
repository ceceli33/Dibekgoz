from compact7 import *
def one(args):
    i,s,m=args
    d=p.load(HOME/f'alt/cache/{s}.npz')
    x,q,t=p.world.training(p.data(),73620401000+i,6400,.15)
    v=net(s)
    y,f,b=n.first(v,x,q)
    assert np.array_equal(f,d['f'])
    on=n.call(gh()[0],f)[0]
    tar=n.pos(t,m['knots'])
    out=[calc(m,x,q,j) for j in (0,1)]
    hits=np.column_stack([n.pos(a,m['knots'])==tar for a,b1 in out])
    meta=np.stack([np.column_stack([b1,np.abs(mind.angle(a)-mind.angle(y)),f]) for a,b1 in out],1)
    return info(x,q,y,f,b),hits,on,(n.pos(y,m['knots'])==tar),meta
def create():
    m=model()
    print('bölüm',m['cluster'],flush=True)
    folder=S/'data1';folder.mkdir()
    np.savez(folder/'brain.npz',**m)
    with ProcessPoolExecutor(5)as ex:
        for i,v in enumerate(ex.map(one,[(k,s,m)for k,s in enumerate(p.JOBS)])):
            np.savez(folder/f'{i}.npz',**dict(zip(['u','hits','on','first','meta'],[z.astype('f') if z.dtype.kind=='f' else z for z in v])))
            if i%10==0:print(i,flush=True)
if __name__=='__main__':create()
