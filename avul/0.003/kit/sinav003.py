"""25–30. Kilitten sonra ağırlık ve değerlendirme koşulları değişmez."""
import lab as L
from secim import *
import subprocess

def spec():
    m,v=read(log/'22.json')['karar'].split('_')
    return m,v,[m,'trafo','son','ortalama']

def params_digest(arrs):
    return hashlib.sha256(b''.join(a.tobytes() for a in arrs)).hexdigest()
def digest():
    paths=[Path('PLAN.md'),Path('plan.sha256'),*Path('kit').glob('*.py'),*root.glob('p[0123].npy'),
           *root.glob('r24/*/*.npz'),*(log/f'{i:02}.json' for i in range(1,25))]
    return {str(path):sha(path) for path in paths}
def oldcheck():
    base=Path('korunmus')
    assert all(read(base/'temel/yerel/karar.json')['ortak'])
    for j in ('kilit.json','rapor/0.json','rapor/1.json','rapor/3.json','rapor/4.json'):
        assert sha(base/'deney'/j)==sha(p2/'kayit'/j)
    for a in [p0,p2,base/'temel']:
        for line in (a/'MANIFEST.sha256').read_text().splitlines():
            h,f=line.split('  ',1)
            assert sha(a/f)==h
    for t in (p0,base/'temel'):
        assert sha(t/'MANIFEST.sha256')==read(log/'01.json')['temel']
def freeze():
    for s in (4,5):assert not (root/f'p{s}.npy').exists()
    m,v,ms=spec()
    assert sha(Path('PLAN.md'))==Path('plan.sha256').read_text().split()[0]
    assert len(list((root/'r24').glob('*/*.npz')))==24
    oldcheck()
    assert Path('kit/sayim.py').is_file()
    L.VIEW=v
    for model in ms[2:]:
        path=root/'r24'/model;path.mkdir()
        for i in range(12):
            a=askfit(method(model,i,[]),i)
            with (path/f'{i:02}.npz').open('xb') as f:np.savez_compressed(f,**{f'a{k}':x for k,x in enumerate(a)})
    pc=[params_digest(pca(i)) for i in range(12)] if v=='cift' else []
    evt(25,dict(kaynak=digest(),aday=m,giris=v,modeller=ms,baraj=limit,ortalama=.8,pca=pc,ogrenci=12,n=N,
                havuzlar=[4,5],ornekleme=10000))
def intact():
    info=read(log/'25.json')
    assert digest()==info['kaynak']
    assert list(limit)==info['baraj'] and N==info['n'] and spec()[2]==info['modeller']
def one(arg):
    i,s=arg
    m,v,ms=spec()
    L.VIEW=v
    if v=='cift':assert params_digest(pca(i))==read(log/'25.json')['pca'][i]
    out={}
    for name in ms:
        p,a=load('r24',name,i)
        fn=method(name,i,p)
        q,raw=assess(i,s,N,fn,a)
        q['i']=i
        out[name]=(q,raw)
    return out
def test(s):
    with ProcessPoolExecutor(int(os.environ.get('JOBS','4'))) as pool:
        results=list(pool.map(one,[(i,s) for i in range(12)]))
    return ({m:[v[m][0] for v in results] for m in spec()[2]},
            {m:np.stack([v[m][1] for v in results]) for m in spec()[2]})
def ci(a,s):
    a=np.array(a)
    j=np.random.default_rng([3901,s]).integers(0,len(a),(10000,len(a)))
    return np.percentile(a[j].mean(1),[2.5,97.5],axis=0)
def info(rows,s):
    a=np.array([r['alan'] for r in rows])
    b=a.mean(0)
    counts={k:sum(r[k] for r in rows) for k in ('ilk','yanlis','son','duzelen','bozulan','talep','rastgele','rast_beklenti','hepsi','hep_duzelir')}
    ok=b>=limit
    ok[-1]=ok[-1] and all(r['yanlis']>0 for r in rows)
    return dict(alan=b,barajlar=ok,ortalama=b.mean(),gec=bool(ok.all() and b.mean()>=.8),
                aralik=ci(a,s),ort_aralik=ci(a.mean(1),s),egri=np.mean([q['egri'] for q in rows],0),
                sayac=counts,net_fayda=np.mean([q['net_fayda'] for q in rows]))
def exam(s):
    intact()
    assert s in (4,5)
    rows,raw=test(s)
    write(root/f'final{s}.json',rows)
    with (root/f'raw{s}.npz').open('xb') as f:np.savez_compressed(f,**raw)
    evt(s+22,dict(havuz=sha(root/f'p{s}.npy'),sonuclar={k:info(v,s) for k,v in rows.items()}))
def pairs():
    m,v,ms=spec()
    d={}
    for s in (4,5):
        rows=read(root/f'final{s}.json')
        # Son sütun, başlangıçtaki hata oranından bağımsız aynı 256 sorudaki son isabet.
        a={k:np.array([q['alan'][:7]+[q['son']/N] for q in qs]) for k,qs in rows.items()}
        d[str(s)]={}
        for name in ms[1:]:
            delta=a[m]-a[name]
            d[str(s)][name]=dict(fark=delta.mean(0),aralik=ci(delta,s),ortalama=delta.mean(),ort_aralik=ci(delta.mean(1),s))
        r=rows[m]
        gap=np.array([(q['son']-q['rast_beklenti'])/N for q in r])
        d[str(s)]['istek_rastgele_farki']={'ortalama':gap.mean(),'aralik':ci(gap,s)}
    evt(28,d)
def repeatcheck():
    import sayim
    out={}
    for s in (4,5):
        vals=sayim.dogrula(s)
        for m,b in vals.items():
            assert np.allclose(b,read(log/f'{s+22}.json')['sonuclar'][m]['alan'],atol=1e-12,rtol=0)
        out[str(s)]=vals
    oldcheck()
    env=dict(os.environ,AVUL001=str(Path('korunmus/temel').resolve()),AG002=str(Path('korunmus/deney/agirlik/ozgur').resolve()))
    subprocess.run([sys.executable,'-B',__file__,'tekrar'],env=env,check=True)
    evt(29,dict(bagimsiz_sayim=out,temiz_kokte_yeniden_okuma=2,ayni_ham_karar=True,aday_sifirdan_tekrar=1))
def newprocess():
    intact()
    m,v,ms=spec()
    L.VIEW=v
    p,_=learn(0,m,STEPS,.003)
    a=askfit(method(m,0,p),0)
    orig,gate=load('r24',m,0)
    assert all(np.array_equal(x,y) for x,y in zip(p+a,orig+gate,strict=True))
    for s in (4,5):
        rows,raw=test(s)
        with np.load(root/f'raw{s}.npz') as data:
            assert set(data.files)==set(ms)
            assert all(np.array_equal(raw[t],data[t]) for t in ms)
def finish():
    intact()
    oldcheck()
    m=spec()[0]
    both=[read(log/f'{j}.json')['sonuclar'][m] for j in (26,27)]
    assert read(log/'29.json')['ayni_ham_karar']
    evt(30,dict(aday=m,giris=spec()[1],soru_sayisi=2*12*8*N,iki_havuz=[q['gec'] for q in both],
                ortak=np.array([q['barajlar'] for q in both]).all(0),ortalama=[q['ortalama'] for q in both],
                karar='GEÇTİ' if all(q['gec'] for q in both) else 'GEÇMEDİ'))
def main():
    if len(sys.argv)>1 and sys.argv[1]=='tekrar':
        newprocess()
        return
    if not (log/'25.json').exists():freeze()
    intact()
    from bankalar import bankalar
    bankalar(6)
    for s in (4,5):
        if not (log/f'{s+22}.json').exists():exam(s)
    if not (log/'28.json').exists():pairs()
    if not (log/'29.json').exists():repeatcheck()
    if not (log/'30.json').exists():finish()
if __name__=='__main__':main()
