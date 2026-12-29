"""Dış puanlama ve ikiz deneyler. Model yalnız gözlem tensörünü alır."""
from temel import *
from ciz import bank
import tahmin
BASE=['son','cogunluk','hareketli','eski']
def world(seed,n):
    r=np.random.default_rng(seed)
    j=np.arange(n)
    # Değişken olay anı. Geçmişteki gizli gerçek zamanla değişebilir.
    t=r.integers(6,21,n)
    rates=r.uniform(.005,.32,(n,1))
    noise=r.uniform(.03,.42,(n,1))
    ch=(r.random((n,20))<rates)*r.integers(1,16,(n,20))
    truth=(r.integers(16,size=(n,1))+ch.cumsum(1))%16
    past=(truth+(r.random(truth.shape)<noise)*r.integers(1,16,truth.shape))%16
    a=truth[j,t-1]
    b=(a+r.integers(1,16,n))%16
    style=r.random((n,32)).argsort(axis=1)
    # Eş bozulma, aynı çiftte aynı görsel bozucuyu kullanır.
    common=r.random((n,2))<noise
    distractor=r.random((n,2,16))
    for h in (a,b):distractor[j,:,h]=2.
    c=distractor.argmin(-1)
    seq=np.zeros((2,n,23),dtype=int)
    seq[:,:,:20]=past*32+style[:,:20]
    seq[:,j,t]=b*32+style[j,t]
    for arm,q in enumerate((b,a)):
        for u in range(2):
            seq[arm,j,t+u+1]=np.where(common[:,u],c[:,u],q)*32+style[j,t+u+1]
    refs=np.stack((a*32+style[:,23],b*32+style[:,24]),1)
    assert np.all(a!=b)
    assert np.all((seq[0]==seq[1])|(np.arange(23)>t[:,None]))
    return seq,refs,t,common
def unit(x):
    v=x.astype('d')
    return v/np.maximum(1.e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def readout(name,p,x):
    x.setflags(write=False)
    if name=='eski':
        arms,pay=akis10.infer(p,x)
        y=np.concatenate([x[:,:1],(arms*pay[0][...,None]).sum(2)],axis=1)
    elif name in BASE:y=getattr(tahmin,name)(x)
    else:y=import_module(name).predict(p,x)
    assert y.shape==x.shape and np.isfinite(y).all()
    return y
def scores(name,p,h,data,seed,audit):
    seq,ref,t,common=data
    rng=np.random.default_rng(seed)
    total=len(t)
    # Her tahmin yalnız mevcut öneği içerir. İlerisi gönderilmez.
    answer=np.empty((2,total,3))
    check=0.
    for m in np.unique(t):
        j=np.flatnonzero(t==m)
        n=len(j)
        raw=seq[:,j,:m+3].reshape(2*n,-1)
        order=rng.permutation(2*n)
        x=h[raw[order]].copy()
        y=readout(name,p,x)
        if audit:
            subset=rng.choice(2*n,min(4,2*n),replace=False)
            for end in (m+1,m+2,m+3):
                z=readout(name,p,x[subset,:end].copy())
                check=max(check,float(np.abs(z-y[subset,:end]).max()))
            z=readout(name,p,x[:1].copy())
            check=max(check,float(np.abs(z-y[:1]).max()))
        v=unit(y[np.argsort(order),-3:]).reshape(2,n,3,32)
        check=max(check,float(np.abs(v[0,:,0]-v[1,:,0]).max()))
        dy=unit(h[ref[j]])
        d=(v*(dy[:,1]-dy[:,0])[None,:,None,:]).sum(-1)
        answer[:,j]=d
    assert check<1.e-5, (name,check)
    assert np.max(np.abs(answer[0,:,0]-answer[1,:,0]))<1.e-5
    return answer,check
def rates(d):
    diff=d[0]-d[1]
    return dict(degisim=float((d[0]>0).mean()),hata=float((d[1]<0).mean()),
                ikiz=float(((diff>1.e-9)+.5*(abs(diff)<=1.e-9)).mean()),
                dengeli=float(np.mean([d[0]>0,d[1]<0])),adet=int(d.shape[1]))
def worker(job):
    index,i,n,names,hav=job
    seed=90700000+10000*index+i
    data=world(seed,n)
    h=frozen(i,hav)
    equal=data[-1][:,1]
    impossible=data[-1].all(1)
    result={}
    for name in BASE+names+(['sifir'] if index>=3 else []):
        if name=='sifir':
            p=[np.zeros_like(a) for a in load(i,'ozgur')]
        else:p=load(i,name)
        for v in p:v.setflags(write=False)
        answer,check=scores('ozgur' if name=='sifir' else name,p,h,data,seed+3900,True)
        d=answer[:,:,-1]
        if impossible.any():assert np.max(abs(d[0,impossible]-d[1,impossible]))<1.e-6
        if name=='son':assert np.max(abs(d[0,equal]-d[1,equal]))<1.e-6
        correct=np.stack((d[0]>0,d[1]<0))
        if name=='son':copy=correct
        result[name]={**rates(d),'ayni_son':rates(d[:,equal]),'tam_ayni':int(impossible.sum()),
            'ayni_iki':rates(d[:,impossible]) if impossible.any() else None,
            'yalniz_son_ayni':rates(d[:,equal&~impossible]),
            'son_farkli':rates(d[:,~equal]),
            'ilk':rates(answer[:,:,0]),'tek':rates(answer[:,:,1]),'kontrol':check,
            'kurtarilan':int((correct&~copy).sum()),'bozulan':int((~correct&copy).sum()),
            'bayt':sum(q.nbytes for q in p)}
        if index>=3:
            path=OUT/'sayilar'/str(index)/name
            path.mkdir(parents=True,exist_ok=True)
            with (path/f'{i:02}.npy').open('xb') as f:np.save(f,answer,allow_pickle=False)
    return result
def interval(x,idx):
    x=np.array(x)
    lo,hi=np.quantile(x[idx].mean(1),[.025,.975])
    return [float(x.mean()),float(lo),float(hi),int((x>.5).sum())]
def decide(raw):
    ids=np.random.default_rng(288204).integers(len(raw),size=(10000,len(raw)))
    out={}
    for name in raw[0]:
        vals=[row[name] for row in raw]
        z={k:interval([q[k] for q in vals],ids) for k in ('degisim','hata','ikiz','dengeli')}
        z['ayni_son']={k:interval([q['ayni_son'][k] for q in vals],ids) for k in ('degisim','hata','ikiz','dengeli')}
        z['fark']={b:interval([q[name]['dengeli']-q[b]['dengeli'] for q in raw],ids)[:3] for b in BASE}
        z['kurtarilan']=sum(q['kurtarilan'] for q in vals)
        z['bozulan']=sum(q['bozulan'] for q in vals)
        z['bayt']=vals[0]['bayt']
        for key in ('ayni_iki','yalniz_son_ayni','son_farkli','ilk','tek'):
            if all(q[key] for q in vals):
                z[key]={k:interval([q[key][k] for q in vals],ids) for k in ('degisim','hata','ikiz','dengeli')}
        z['ayni_fark']={b:interval([q[name]['ayni_son']['dengeli']-q[b]['ayni_son']['dengeli'] for q in raw],ids)[:3] for b in BASE}
        z['n']=sum(q['adet'] for q in vals)
        z['isabet']=[sum(round(q[key]*q['adet']) for q in vals) for key in ('degisim','hata')]
        z['gec']=len(raw)==12 and z['n']==7680 and 5*min(z['isabet'])>=4*z['n'] and z['ikiz'][1]>.5 and z['ikiz'][3]>=8
        out[name]=z
    return out
def run(index,names):
    kontrol()
    count,n=(4,320) if index==0 else (12,640)
    h=bank(index)
    with ProcessPoolExecutor(JOBS) as pool:
        rows=list(pool.map(worker,[(index,i,n,names,h) for i in range(count)]))
    q=decide(rows)
    rank=sorted(names,key=lambda a:(-min(q[a]['degisim'][0],q[a]['hata'][0]),q[a]['bayt'],a))
    for a,v in q.items():
        print(index,a,*[round(v[t][0]*100,3) for t in ('degisim','hata','dengeli','ikiz')],round(v['ayni_son']['dengeli'][0]*100,3),v['gec'],flush=True)
    print('sıra',rank)
    write(f'rapor/{index}.json',dict(ozet=q,sira=rank,satir=rows))
if __name__=='__main__':
    index=int(sys.argv[1])
    assert 0<=index<=2
    run(index,sys.argv[2:])
