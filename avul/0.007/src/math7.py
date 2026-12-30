from setup7 import *
import compress7,fourgen,fournet,secrets
D=S/'transfer'
def lock():
    sources=[S/k for k in ('setup7.py','compress7.py','fournet.py','fourgen.py','math7.py','MATH.md')]
    sources.extend([HOME/'project/avul/0.005/src'/x for x in ('compose.py','world.py','senses.py')])
    sources+=sorted((HOME/'six/weights').glob('*.npz'))
    sources.append(D/'model.npz')
    return {str(f.relative_to(HOME)):p.sha(f) for f in sources}
def one(t):
    bank=np.concatenate([np.load(D/f'z{z+2*t}.npy')for z in (3801,3802)],axis=2)
    seed=p.read(D/'seed.json')['seed']+t
    x,q,y,opts,gold,group=fourgen.make(bank,seed,1024)
    m=p.load(D/'model.npz')
    r=np.random.default_rng(700857+t)
    ctrl=dict(m,out=r.permutation(m['out'].ravel()).reshape(m['out'].shape))
    res={};store=dict(x=x,q=q,opts=opts,gold=gold,group=group)
    for name,brain,z in [('main',m,x),('swap',m,np.roll(x,1,axis=0)),('scramble',ctrl,x)]:
        a=fournet.predict(brain,z,q)
        assert np.isfinite(a).all()
        h=p.ok(p.world.score(a,opts,gold))
        exact=n.pos(a,m['knots'])==n.pos(y,m['knots'])
        assert np.array_equal(h,p.ok(p.world.score(a,opts[:,::-1],3-gold)))
        store[name]=a
        res[name]=dict(ok=h.sum(),exact=exact.sum(),groups=[h[group==k].sum()for k in (0,1)])
    np.savez_compressed(D/f'pool{t}.npz',**store)
    res['pass']=bool(res['main']['ok']>=1024*.85 and res['main']['exact']>=1024*.8 and all(res['main']['ok']-res[nm]['ok']>=1024*.20 for nm in ['swap','scramble']))
    return res
if __name__=='__main__':
    D.mkdir()
    np.savez(D/'model.npz',**compress7.compress([p.load(HOME/f'six/weights/{s}.npz') for s in p.JOBS]))
    p.save(D/'lock.json',lock())
    seed=int(sys.argv[1])if len(sys.argv)>1 else 8000000000000+secrets.randbelow(900000000000)
    p.save(D/'seed.json',dict(seed=seed,lock=p.sha(D/'lock.json')))
    with ProcessPoolExecutor(3) as ex:list(ex.map(p.senses.make,range(3801,3805),[D]*4))
    a=[one(t) for t in (0,1)]
    assert lock()==p.read(D/'lock.json')
    p.save(D/'results.json',a)
    print(a)
