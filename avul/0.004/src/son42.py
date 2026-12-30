from egit42 import *
from ci42 import ci
def check():
    shaok('KILIT.sha256')
    assert val(50)['ozet']==h('KILIT.sha256')
def run_one(i,k):
    j,m,_,_=val(31)['ayar'];p=oku('kilit/ortak.npz')
    v=code(j,p,k);b=code(j,p,k+1);models=yukle(i)
    seed=490100+k*3000+i*100
    q=models[m]
    a=eval10(v,b,q,m,seed)
    o=ilk_model(i,k,seed)
    assert np.array_equal(a[...,0],o[...,0])
    fx=eval10(v,b,models['fixed'],'fixed',seed)
    y,z=pass2(v,b,models['review'],seed)
    assert all(np.array_equal(out[...,0],a[...,0]) for out in (fx,y,z))
    return dict(ana=a,eski=o,sabitkapi=fx,gecis1=y,gecis2=z,**yan(v,b,q,m,seed))
def kos(k):
    f(k);f(k+1)
    with ProcessPoolExecutor(3) as pool:
        ds=list(pool.map(run_one,range(12),[k]*12))
    return {name:np.stack([d[name] for d in ds]) for name in ds[0]}
def son(k,t):
    check()
    d=kos(k)
    a=d['ana']
    assert a.shape==(12,10,256,2) and a.dtype==np.int8
    assert (a[:,2:,::2,0]!=a[:,2:,1::2,0]).all()
    np.savez('sonuc/'+t+'.npz',**d)
    raw=dogru(a).sum((0,2));s=100*raw/3072;ok=100*raw>=3072*bar
    print(t,s,s.mean(),flush=True)
    rec(51 if t=='A' else 52,'Yeni sınav havuzu '+t,adet=raw,puan=s,ortalama=s.mean(),alan=ok,gecis=bool(ok.all() and 100*raw.sum()>=85*30720),
        eski=oran(d['eski']).mean(0),sabitkapi=oran(d['sabitkapi']).mean(0),benzersiz=kontrol(k+1))
    return d
def karsit(d):
    x=dogru(d['ana'][:,2:])
    return dict(ana=100*x.mean(),ikizler=100*(x[:,:,::2]&x[:,:,1::2]).mean((0,2)),tek_sakli=100*dogru(d['tek_sakli']).mean(),**sor(d))
def degisim(d):
    return dict(akis=aki(d),kural=durum(d,9),yaniltma=durum(d,10),kapi=d['kapi'].mean(0))
def ikili(d):
    return dict(iki_gecis=fark(d['gecis1'][:,2:],d['gecis2'][:,2:]),sabitten_ogrenilene=fark(d['sabitkapi'][:,2:],d['ana'][:,2:]))
if __name__=='__main__':
    a=son(3,'A');b=son(5,'B')
    rec(53,'Eşlenmiş ters işlem, tek saklı çift ve örneksiz kontroller',A=karsit(a),B=karsit(b))
    rec(54,'Aynı uzunluktaki geçici ve kalıcı değişimler',A=degisim(a),B=degisim(b))
    rec(55,'Aynı kanıtla ikinci karar ve sabit kapı karşılaştırması',A=ikili(a),B=ikili(b))
    aa,bb,cc=[np.stack([dogru(d[k]) for d in (a,b)]) for k in ('ana','eski','sabitkapi')]
    rec(56,'On bin eşlenmiş öğrenci örneklemesinde yüzde 95 aralıkları',onceki=ci(aa,bb),sabite_gore=ci(aa,cc))
