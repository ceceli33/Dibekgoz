"""Değişim hızını akışlar arasında karşılaştırmanın etkisi. Kararı değiştirmez."""
from egit10 import *
import akis10 as a
def worker(job):
    i,d,p=job
    h=field(i,p)
    w=weights(d,'akis10',i)
    x,change,wrong,_=a.world(np.random.default_rng(63000000+p*100000+i*1000+800),h,640,False)
    arms,(pay,plain,fixed)=a.infer(w,x[:,:-1])
    speed=pay[:,4:]@a.R
    up=change[:,5:-1]&~wrong[:,5:-1]
    bad=~change[:,5:-1]&wrong[:,5:-1]
    both=up.any(1)&bad.any(1)
    pairs=[]
    for k in np.flatnonzero(both):
        pairs.append(a.auc(speed[k,up[k]],speed[k,bad[k]]))
    # Ek ölçümde çevrime giren yeniliğin yönüyle karışımın ne kadar hizalandığına bak.
    # Yukarıdaki hıza kıyasla içerik de hesaba girer. Sınav puanında kullanılmaz.
    pred=a.a._unit((pay[:,:,:,None]*arms).sum(2))
    actual=a.a._unit(x[:,5:-1])
    diff=((pred[:,4:]-pred[:,3:-1])*actual).sum(-1)
    signed=[a.auc(diff[k,up[k]],diff[k,bad[k]]) for k in np.flatnonzero(both)]
    return dict(havuz=float(a.auc(speed[up],speed[bad])),ic=float(np.mean(pairs)),
                fark=float(np.mean(signed)),kapsam=int(both.sum()))
def detail(d,p,out):
    with ProcessPoolExecutor(int(os.getenv('JOBS',4))) as pool:
        rows=list(pool.map(worker,[(i,d,p) for i in range(12)]))
    main=read(out/f'{p}.json')
    assert all(r['havuz']==q['akis']['auc'] for r,q in zip(rows,main))
    ids=np.random.default_rng(34190001).integers(0,12,(10000,12))
    def stat(k):
        x=np.array([v[k] for v in rows])
        lo,hi=np.quantile(x[ids].mean(1),[.025,.975])
        return dict(mean=float(x.mean()),lo=float(lo),hi=float(hi))
    result=dict(rows=rows,stats={k:stat(k) for k in rows[0]})
    dump(out/f'{p}_ek.json',result)
    print('Aynı akış',p,result['stats'])
if __name__=='__main__':detail(sys.argv[1],int(sys.argv[2]),Path(sys.argv[3]))
