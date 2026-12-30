from olc import *
import guvence
def stamp():
    files=[Path('PLAN_REV2.md'),Path('onkayit.sha256'),*Path('src').glob('*.py'),*Path('kit').glob('*.py'),
           *(S/f'{i:02}.json' for i in range(1,25)),*(C/f'model{i:02}.npz' for i in range(12)),
           *(C/f'b{s}.npy' for s in [0,1,2,3,8])]
    return {str(f):sha(f) for f in files}
def lock():
    assert not any((C/f'b{s}.npy').exists() for s in [4,5,6,7])
    assert sha('PLAN_REV2.md')==Path('onkayit.sha256').read_text().split()[0]
    z=guvence.denetle()
    vals=read(S/'22.json')
    evt(25,dict(aday=vals['secim'],istek=vals['esik'],okuma=COST,dosyalar=stamp(),gecmis=z,baraj=L.limit,ortalama=.8,n=256,ogrenci=12))
def intact():
    assert read(S/'25.json')['dosyalar']==stamp()
def bs(v,s):
    b=np.random.default_rng([3213,s]).integers(12,size=(10000,12))
    return np.quantile(np.asarray(v)[b].mean(1),[.025,.975],axis=0)
def summary8(a,s):
    v=tekrar_say.say(a)
    first,final,request,full=a[:,7].transpose(1,0,2)
    bad=~first
    corrected=final&bad
    broken=first&~final
    cnt=bad.sum(1)
    m=np.column_stack((a[:,:7,0].mean(-1),corrected.sum(1)/cnt.clip(min=1)))
    assert np.allclose(v['alan'],m.mean(0))
    rv=first.mean(1)+request.mean(1)*(full.mean(1)-first.mean(1))
    assert np.isclose(rv.mean(),v['rast'])
    diff=final.mean(1)-rv
    ok=m.mean(0)>=L.limit
    ok[7]&=bool((cnt>0).all())
    v.update(toplam=int(a.shape[0]*a.shape[-1]),ilk=int(first.sum()),hata=int(bad.sum()),duzelen=int(corrected.sum()),bozulan=int(broken.sum()),
        talep_n=int(request.sum()),hepsi=full.mean(),fark=diff.mean(),fark_aralik=bs(diff,s),puan=m.mean(),aralik=bs(m,s),puan_aralik=bs(m.mean(1),s),
        gecti=ok,sekiz=bool(ok.all() and m.mean()>=.8))
    return v
def examone(arg):
    s,i=arg
    ln=read(S/'25.json')
    t=config(ln['aday'],i)
    net=Net(t,load(f'model{i:02}'),s)
    a,u=wrap(net,i,s,ln['n'],ln['okuma'],ln['istek'])
    raw=base(i,s)
    return a,raw,u
def allrows(s):
    with ProcessPoolExecutor(int(os.getenv('JOBS','4'))) as pool:
        res=list(pool.map(examone,[(s,i) for i in range(12)]))
    return np.stack([r[0] for r in res]),np.stack([r[1] for r in res]),[r[2] for r in res]
def exam(s):
    intact()
    a,b,u=allrows(s)
    d=summary8(a,s);old=summary8(b,s)
    with (C/f'sinav{s}.npz').open('xb') as f:np.savez_compressed(f,aday=a,onceki=b)
    save(C/f'kullanim{s}.json',u)
    tot=[sum(sum(row[k]) for row in u) for k in ('ilk_paket','ilk_kart')]
    extra=d['talep']<old['talep'] and d['fark']>0 and d['gecti'][7]
    evt(22+s,dict(aday=d,onceki=old,ek_istek=bool(extra),oran=np.mean([r['oran'] for r in u],0),
      ilk_paket_kart=tot,ham=sha(C/f'sinav{s}.npz'),havuz=sha(C/f'b{s}.npy'),
      esit_soru_farki=np.array(d['alan'])-old['alan']))
def diagone(a):
    i,s=a
    t=config(read(S/'25.json')['aday'],i)
    net=Net(t,load(f'model{i:02}'),s)
    return diagnostic(net,i,s,256)
def controls():
    intact()
    results={}
    with ProcessPoolExecutor(int(os.getenv('JOBS','4'))) as pool:
        for s in range(4,8):
            r=list(pool.map(diagone,[(i,s) for i in range(12)]))
            save(C/f'tani{s}.json',r)
            results[str(s)]=summary(r)
    evt(28,dict(kontrol=results,dosya={str(j):sha(C/f'b{j}.npy') for j in range(4,8)}))
def recount():
    intact()
    for s in (4,5):
        a,b,u=allrows(s)
        with np.load(C/f'sinav{s}.npz') as f:
            assert np.array_equal(f['aday'],a) and np.array_equal(f['onceki'],b)
        assert u==read(C/f'kullanim{s}.json')
        prev=read(S/f'{s+22}.json')
        for arr,k in ((a,'aday'),(b,'onceki')):
            assert np.allclose(score(arr)['alan'],prev[k]['alan'],atol=1.e-12,rtol=0)
            assert np.isclose(score(arr)['istek'],prev[k]['talep'])
    evt(29,dict(ham_tekrar=98304,sayim=True,koruma=guvence.denetle()))
def decide():
    intact()
    results=[read(S/f'{j}.json') for j in (26,27)]
    ok=np.array([r['aday']['gecti'] for r in results]).all(0)
    assert read(S/'29.json')['sayim']
    evt(30,dict(iki_sinav=ok,puan=[r['aday']['puan'] for r in results],sinav=bool(all(v['aday']['sekiz'] for v in results)),
        istek=bool(all(v['ek_istek'] for v in results)),uygulama=49152))
def run():
    if not (S/'25.json').exists():lock()
    intact()
    pools(range(8))
    for s in [4,5,6,7]:features(s,read(S/'25.json')['aday'][1])
    for s in (4,5):
        if not (S/f'{s+22}.json').exists():exam(s)
    if not (S/'28.json').exists():controls()
    if not (S/'29.json').exists():recount()
    if not (S/'30.json').exists():decide()
if __name__=='__main__':run()
