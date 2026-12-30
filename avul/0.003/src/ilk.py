from veri import *
import lab as L,secim
def onceki(w):
    i,s=w
    L.VIEW='cift'
    p,a=secim.load('r24','uzay',i)
    q,raw=L.assess(i,s,256,L.method('uzay',i,p),a)
    with np.load(f'once/lab/raw{s}.npz') as f:assert np.array_equal(raw,f['uzay'][i])
    return q['alan']
def temel():
    d=read('once/ozet/25.json')
    for key,h in d['kaynak'].items():
        f=Path('once')/key if key.startswith(('lab/','ozet/')) else Path(key)
        assert sha(f)==h,key
    with ProcessPoolExecutor(4) as pool:
        a=np.array(list(pool.map(onceki,[(i,s) for s in [4,5] for i in range(12)]))).reshape(2,12,8).mean(1)
    evt(1,dict(tekrar=a,birebir=24,gecen=(a>=L.limit).all(0)))
    evt(2,dict(gecmis=len(old()),havuz={str(j):sha(C/f'b{j}.npy') for j in range(4)},bayt=[28,140,588]))
    import denet
    evt(3,denet.denetle())
if __name__=='__main__':temel()
