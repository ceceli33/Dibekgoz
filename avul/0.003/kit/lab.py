"""Ortamdan öğreniciye yalnız iç görsel etkinlikler iletilir."""
import os, sys, json, hashlib, importlib, time
from pathlib import Path
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
sys.dont_write_bytecode=True
if not __debug__:raise ValueError('Denetimler açık olmalı.')
import duyu,panolar as ortam,istek
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
p0=Path(os.environ['AVUL001']); p2=Path(os.environ['AVUL002'])
root=Path(os.environ.get('DENEY','lab'))
log=Path(os.environ.get('OZET','ozet'))
limit=np.array([.90,.85,.85,.80,.80,.75,.75,.80])
def write(file,x):
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('x') as f:json.dump(x,f,allow_nan=False,ensure_ascii=False,sort_keys=True,indent=1,default=lambda v:v.tolist())
def read(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def unit(x):return (x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)).astype('f')
def evt(j,x):
    write(log/f'{j:02}.json',x)
    print('Tur',j,str(x)[:190],flush=True)
VIEW='temel'
@lru_cache(maxsize=2)
def pca(i):
    from tani_sayi import decode
    p=np.load(root/'p0.npy')
    # Sabit iki gözlem yoluna aynı norm. Sınıf ve görev girişi yok.
    a=np.concatenate((unit(duyu.encode(i,p)),unit(decode(p))),axis=2).reshape(-1,56).astype('d')
    mu=a.mean(0);x=a-mu
    _,w=np.linalg.eigh(x.T@x)
    w=w[:,-32:]
    w*=np.where(w[np.abs(w).argmax(0),np.arange(32)]<0,-1,1)
    return mu,w
@lru_cache(maxsize=4)
def bank_view(i,s,view):
    packets=np.load(root/f'p{s}.npy')
    # Tabloya her bir seferde bir ve aynı 28 baytlık görüntü işlevi uygulanır.
    h=unit(duyu.encode(i,packets))
    if view=='cift':
        from tani_sayi import decode
        mu,w=pca(i)
        h=unit((np.concatenate((h,unit(decode(packets))),axis=2)-mu)@w)
    return h
def bank(i,s):return bank_view(i,s,VIEW)
def dataset(i,s,n,group,mode=0):
    r=np.random.default_rng([313003,i,s,group,mode])
    b=bank(i,s)
    x,z,ref,pos=ortam.render(r,b,n,group,s)
    if group>=7 and mode==1:x=ortam.show(x,r.choice([0,1,2,3,5],n))
    for v in (x,z,ref,pos):v.setflags(write=False)
    return x,z,ref,pos
def learn(i,name,steps,rate):
    mod=importlib.import_module(name)
    model=mod.init(83001+i)
    m=[np.zeros_like(a) for a in model];v=[a.copy() for a in m]
    r=np.random.default_rng(247700+i)
    trace=[]
    for step in range(1,steps+1):
        if (step-1)%64==0:
            # Akışlar sonlu, eğitimde gerçek görüntü dışında hedef yok.
            xs=[];zs=[]
            for g in range(1,9):
                a,b,_,_=ortam.render(r,bank(i,0),1024,g,0)
                if g>=7:a=ortam.show(a,r.choice([0,1,2,3,5],len(a)))
                xs.append(a);zs.append(b)
            seq=r.permutation(8192)
            x=np.concatenate(xs)[seq]
            z=np.concatenate(zs)[seq]
        l=(step-1)%64*128
        y,cache=mod.forward(model,x[l:l+128])
        target=z[l:l+128]
        norm=np.maximum(1.e-6,np.linalg.norm(y,axis=-1,keepdims=True))
        p=y/norm
        sim=(p*target).sum(axis=1,keepdims=True)
        grad=(sim*p-target)/norm/len(p)
        grads=mod.backward(model,cache,grad)
        lr=rate*(1. if step<=.8*steps else .4)*np.sqrt(1-.999**step)/(1-.9**step)
        for a,g,u,w in zip(model,grads,m,v,strict=True):
            u*=.9;u+=.1*g;w*=.999;w+=.001*g*g
            a-=lr*u/(np.sqrt(w)+1e-8)
        if step==1 or step%64==0:trace.append(float(sim.mean()))
    assert all(np.isfinite(a).all() for a in model)
    return model,trace
def method(name,i,params):
    if name=='son':return lambda x:x[:,-1].copy()
    if name=='ortalama':return lambda x:x.mean(1)
    if name=='onceki':
        sys.path.insert(0,str(p2/'kit'))
        import ozgur
        with np.load(Path(os.environ['AG002'])/f'{i:02}.npz') as v: pp=[v[k] for k in v.files]
        def old(x):
            # Boş hücre gözlem değildir. İçteki delikleri öne taşı.
            a=np.any(x,axis=2)
            y=np.zeros_like(x[:,0])
            for j in np.unique(a.sum(1)):
                k=a.sum(1)==j
                y[k]=ozgur.predict(pp,x[k][a[k]].reshape(k.sum(),j,32))[:,-1]
            return y
        return old
    model=importlib.import_module(name)
    if name=='ani':return lambda x:model.predict(params,x)
    return lambda x:model.forward(params,x)[0]
def correct(y,ref,pos):
    scores=np.einsum('bij,bj->bi',ref,unit(y))
    return (np.argmax(scores,1)==pos)&((scores==scores.max(1,keepdims=True)).sum(1)==1)
def askfit(fn,i):
    x,z,*_=dataset(i,0,3072,8,2)
    return istek.fit(fn(ortam.show(x,1)),fn(ortam.show(x,3)),z,804300+i)
def assess(i,s,n,fn,a,details=True):
    rows=[]; metrics={};out=[]
    for group in range(1,9):
        x,z,ref,pos=dataset(i,s,n,group)
        if group==7:
            curve=[]
            for cnt in (0,1,2,3,5):
                b=correct(fn(ortam.show(x,cnt)),ref,pos)
                curve.append(b.mean())
                if cnt==3:hit=b
            metrics['egri']=curve
        elif group==8:
            y0=fn(ortam.show(x,1))
            ask=istek.decide(a,y0)
            yes=correct(y0,ref,pos)
            # Model önce karar verir. İstenmeyen örnekler ana okumaya gönderilmez.
            pred=y0.copy()
            if ask.any():pred[ask]=fn(ortam.show(x[ask],3))
            hit=correct(pred,ref,pos)
            full=correct(fn(ortam.show(x,3)),ref,pos)
            rnd=np.random.default_rng([400908,s,i]).permutation(ask)
            assert np.array_equal(hit,np.where(ask,full,yes))
            bad=~yes
            metrics.update(net_fayda=float(np.mean(((unit(pred)-unit(y0))*z).sum(-1)-istek.COST*ask)),
              rast_beklenti=float(yes.sum()+ask.mean()*(full.sum()-yes.sum())), ilk=yes.sum(),yanlis=bad.sum(),duzelen=(bad&hit).sum(),bozulan=(yes&~hit).sum(),
              talep=ask.sum(),hepsi=full.sum(),rastgele=np.where(rnd,full,yes).sum(),son=hit.sum(),
              hep_duzelir=(full&bad).sum())
            rows.append(float(hit[bad].mean()) if bad.any() else 0.)
            out.append(np.stack([yes,hit,ask,full]))
            break
        else:hit=correct(fn(x),ref,pos)
        rows.append(float(hit.mean()))
        out.append(np.tile(hit,(4,1)))
    return dict(alan=rows,ortalama=float(np.mean(rows)),n=n,**metrics),np.stack(out)
def job(arg):
    global VIEW
    name,i,steps,rate,s,n,folder,VIEW=arg
    stamp=time.monotonic()
    if name in ('son','ortalama','onceki'):p,trace=[],[]
    elif name=='ani':
        import ani
        data=[dataset(i,0,1024,g,1) for g in range(1,9)]
        p=ani.fit(np.concatenate([t[0] for t in data]),np.concatenate([t[1] for t in data]),i)
        trace=[]
    else:
        p,trace=learn(i,name,steps,rate)
    fn=method(name,i,p)
    a=askfit(fn,i)
    q,raw=assess(i,s,n,fn,a)
    if folder:
        path=root/folder/name
        path.mkdir(exist_ok=True,parents=True)
        with (path/f'{i:02}.npz').open('xb') as f:np.savez_compressed(f,**{f'w{k}':x for k,x in enumerate(p)},**{f'a{k}':x for k,x in enumerate(a)})
    size=sum(u.nbytes for u in p)
    q.update(giris=VIEW,model=name,i=i,adim=steps,lr=rate,bayt=size,egitim=trace)
    print(name,i,round(time.monotonic()-stamp,2),np.round(np.array(q['alan'])*100,1),flush=True)
    return q
def run(names,ids,steps,s,n,folder='',rate=.003,view='temel'):
    with ProcessPoolExecutor(int(os.environ.get('JOBS','4'))) as pool:
        return list(pool.map(job,[(m,i,steps,rate,s,n,folder,view) for m in names for i in ids]))
if __name__=='__main__':
    tag,steps,s,n,m,folder,rate=sys.argv[1:8]
    x=run(sys.argv[8:],range(int(m)),int(steps),int(s),int(n),'' if folder=='-' else folder,float(rate))
    write(root/(tag+'.json'),x)
