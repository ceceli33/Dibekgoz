from tur import *
import lab as L
STEPS=1536
N=256
MODELS=['uzay','serbest3','baglanti']
def load(folder,m,i):
    with np.load(root/folder/m/f'{i:02}.npz',allow_pickle=False) as v:
        p,a=([v[k] for k in v.files if k.startswith(t)] for t in ('w','a'))
    assert all(np.isfinite(x).all() for x in p+a)
    return p,a
def dev():
    scores={}
    for view in ('temel','cift'):
        f='r21_'+view
        rows=run(MODELS,range(4),STEPS,3,N,f,.003,view)
        write(root/(f+'.json'),rows)
        scores.update({m+'_'+view:avg(rows,m) for m in MODELS})
    evt(21,scores)
    order=sorted(scores,key=lambda k:(-scores[k]['zayif'],-scores[k]['ortalama'],scores[k]['bayt'],k))
    m,v=order[0].split('_')
    rows=run(['trafo'],range(4),STEPS,3,N,'r22',.003,v)
    write(root/'r22.json',rows)
    evt(22,dict(karar=order[0],sira=order,trafo=avg(rows,'trafo'),adim=STEPS))
    L.VIEW=v
    check={}
    for i in range(4):
        p,a=load('r21_'+v,m,i)
        fn=method(m,i,p)
        d=[]
        for g in [3,4,6,7]:
            x,z,ref,pos=dataset(i,3,N,g)
            if g==7:x=ortam.show(x,3)
            r=np.random.default_rng([218,i,g])
            k=r.permutation(N)
            y=fn(x)
            assert np.allclose(fn(x[k]),y[k],atol=1e-5,rtol=1e-4)
            # Örnekler başka bir panodan, son kart aynı. Aynı işlem diğer yönde.
            t=x.copy();t[:,:-1]=x[k,:-1]
            b=x.copy();b[:,-1]=x[k,-1]
            d.append([correct(out,ref,pos).mean() for out in (y,fn(t),fn(b),y[k])])
        check[str(i)]=d
    evt(23,dict(alanlar=[3,4,6,7],sutun=['asli','onceki_karisik','son_karisik','tumu_karisik'],ogrenci=check,ortalama=np.mean(list(check.values()),0)))
    rows=run([m,'trafo'],range(12),STEPS,3,N,'r24',.003,v)
    write(root/'r24.json',rows)
    size={}
    for model in [m,'trafo']:
        mac=int(importlib.import_module(model).train_mac())
        assert mac<=118272
        for i in range(12):
            p,a=load('r24',model,i)
            if i<4:
                pt,at=load('r22' if model=='trafo' else 'r21_'+v,model,i)
                assert all(np.array_equal(b,c) for b,c in zip(p+a,pt+at,strict=True))
        size[model]=dict(mac=mac,agirlik=sum(u.nbytes for u in p),istek=sum(u.nbytes for u in a))
    evt(24,dict(gelisim=profile(rows,[m,'trafo']),maliyet=size,birebir_tekrar=8))
if __name__=='__main__':dev()
