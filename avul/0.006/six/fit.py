from base import *
import deep,iz
from concurrent.futures import ProcessPoolExecutor
import json
W=ROOT/'weights'
R=ROOT/'rounds'
def signature(m):
    import hashlib
    h=hashlib.sha256()
    for key in sorted(m):h.update(m[key].tobytes())
    return h.hexdigest()
def one(item):
    i,s=item
    seed=606309000000+i*100
    b,a,l,k=p.blocks10(s)
    # 12.800 eğitim panosu, her tur yeni 128 pano. Sınav aileleri kapalı.
    x,q,y=p.world.training(p.data(),seed,12800,.12)
    m=deep.start(b,x,np.random.default_rng(seed+1))
    trace=[]
    hist=deep.learn(m,x,q,y,100,observer=lambda m:trace.append(signature(m)))
    assert len(set(trace))==100 and len(hist)==100
    np.savez(W/f'{s}.npz',**m)
    return list(zip(hist,trace))
if __name__=='__main__':
    assert iz.verify(p.OUT)
    np.testing.assert_array_equal(p.data(),p.senses.bank(0))
    W.mkdir();R.mkdir()
    with ProcessPoolExecutor(6) as ex:
        allruns={}
        for s,v in zip(p.JOBS,ex.map(one,enumerate(p.JOBS))):
            allruns[s]=v
            print(s,len(allruns),'x',len(v),flush=True)
    prev=None
    for j in range(100):
        f=R/f'{j+1:03}.json'
        p.save(f,dict(tur=j+1,onceki=prev,ders=[j*128,(j+1)*128],kayip_ve_model={s:v[j] for s,v in allruns.items()}))
        prev=p.sha(f)
    print('100',prev)
