"""004 · Tehlike tahmini ve korunma. CPU, Python 3.10+, NumPy, 001 ve 003D.
Kişisel durum salt okunur. Her satır bağımsız bir yaşam, ortak ağırlık yok.
"""
import argparse
import itertools
import json
from pathlib import Path
import tempfile
import numpy as np
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003D as su

AD = ("003D", "sürekli", "tablo", "doğrusal", "çiftler", "ağ")
SATIR = 64
EGIT = 16*192
SON = EGIT+64+512+1024
CIFT = np.array(list(itertools.combinations(range(8),2)))
X = 2*((np.arange(256)[:,None] >> np.arange(8))&1).astype(float)-1
Z = np.column_stack((X,X[:,CIFT[:,0]]*X[:,CIFT[:,1]],np.ones(256)))


def dunya(d,t):
    # Dış oyun tehlike seçimine tepki vermez. 003D su kararını bağımsız sürdürür.
    a=su.aktar(d)
    o,b=a["d"]["ortam"],a["d"]["birey"]
    o.update(akim=2000000+t,enerji=12,olum=0)
    o["su"]=ilk.cek(o,"akim",2)
    b.update(akim=4000000+t,iz=0)
    a["cevre"]["akim"]=3000000+t
    a["anlam"]=t%2
    a["sira"]=[(t+(-1 if t%8>=4 else 1)*j)%4 for j in range(4)]
    return a


def ortam(t):
    r=np.random.default_rng(t+810000)
    # Her yaşamda farklı algı kabloları ve kutuplar. Model bu eşlemeyi görmez.
    v=X[:,r.permutation(8)]*r.choice([-1,1],8)
    a,b,c=(v[:,:3]>0).T
    rastgele=np.zeros(256,bool)
    rastgele[r.choice(256,64,replace=False)]=True
    tehlike=np.stack((a & b, (a ^ b) & c, rastgele))
    s=r.permutation(256)
    egitim,ayri=s[:192],s[192:]
    olay=np.concatenate([r.permutation(egitim) for _ in range(16)]+[ayri]+
                         [r.permutation(256) for _ in range(6)])
    if np.intersect1d(olay[:EGIT],olay[EGIT:EGIT+64]).size:
        raise AssertionError("İlk görüş ayrımı bozuk")
    # Aynı keşif zamanları. Bu turlarda öğrenen adaylar korunmadan dener.
    return olay,tehlike,r.integers(0,16,SON)==0


def dogum(t):
    r=np.random.default_rng(910000+t)
    return dict(tablo=np.zeros((256,2)),dogru=np.zeros(9),cift=np.zeros(37),
                w=r.normal(0,.32,(8,24)),b=np.zeros(24),
                v=r.normal(0,.15,24),c=np.array(-2.4),enerji=np.full(len(AD),12.))


def baslat(ts):
    kayitlar=[dogum(t) for t in ts]
    m={k:np.stack([z[k] for z in kayitlar]) for k in kayitlar[0]}
    m["dogru"][:,-1]=-2.4
    m["cift"][:,-1]=-2.4
    return m


def lojit(z):
    return 1/(1+np.exp(-np.clip(z,-40,40)))


def tahmin(m,olay):
    # Yalnız görünen sekiz bit ve geçmiş durum.
    x,z=X[olay],Z[olay]
    u=np.column_stack((x,np.ones(len(x))))
    say=m["tablo"][np.arange(len(x)),olay]
    h=np.tanh(np.einsum("bi,bij->bj",x,m["w"])+m["b"])
    p=np.column_stack(((say[:,0]+.25)/(say[:,1]+3),
                      lojit((m["dogru"]*u).sum(1)),
                      lojit((m["cift"]*z).sum(1)),
                      lojit((m["v"]*h).sum(1)+m["c"])))
    return p,(x,u,z,h)


def ogren(m,olay,p,ara,acik,hasar):
    # Korunmuş seçimlerde hata sinyali sıfır. Gizli etiket buraya gelmez.
    x,u,z,h=ara
    sat=np.arange(len(olay))
    m["tablo"][sat,olay,0]+=hasar[:,0]
    m["tablo"][sat,olay,1]+=acik[:,0]
    hata=hasar-p*acik
    m["dogru"]+=.08*hata[:,1,None]*u
    m["cift"]+=.045*hata[:,2,None]*z
    delta=.08*hata[:,3]
    ic=delta[:,None]*m["v"]*(1-h*h)
    m["v"]+=delta[:,None]*h
    m["c"]+=delta
    m["w"]+=x[:,:,None]*ic[:,None,:]
    m["b"]+=ic


def adim(m,olay,kesif,su_aldi,gizli):
    p,ara=tahmin(m,olay)
    # Korunmak 1, korunmasız hasar 6 enerji. Beklenen maliyet eşiği 1/6.
    koru=np.zeros((len(olay),len(AD)),bool)
    koru[:,1]=True
    koru[:,2:]=(p>1/6)&~kesif[:,None]
    hasar=(~koru)&gizli[:,None]
    ogren(m,olay,p,ara,~koru[:,2:],hasar[:,2:])
    e=m["enerji"]
    e[:]=np.minimum(12,e+np.where(su_aldi[:,None],1,-2)-koru-6*hasar)
    olum=e<=0
    e[olum]=12
    # Ölçüm için gizli olayı yalnız değerlendirici karşılaştırır.
    return np.stack((olum,hasar,koru&~gizli[:,None],koru&gizli[:,None]),axis=2)


def hamle(m,ev,teh,kes,sular,i,k):
    olay=ev[:,i]
    gizli=teh[np.arange(len(ev)),k,olay] if i<SON-1024 else np.zeros(len(ev),bool)
    return adim(m,olay,kes[:,i],sular[:,i],gizli)


def denetle(ts,ev,teh,kes,sular):
    m=baslat(ts[:1])
    def oyna(m,i):
        return hamle(m,ev[:1],teh[:1],kes[:1],sular[:1],i,1)
    for i in range(256):
        oyna(m,i)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"gecici.json"
        p.write_text(json.dumps({k:v.tolist() for k,v in m.items()}))
        y={k:np.array(v) for k,v in json.loads(p.read_text()).items()}
        for i in range(256,1280):
            if not np.array_equal(oyna(m,i),oyna(y,i)):
                raise AssertionError("Devam ayrıştı")
        if not all(np.array_equal(y[k],v) for k,v in m.items()):
            raise AssertionError("Öğrenme durumu ayrıştı")
    print("Aynı olay dizisinde risk durumunun 1024 adım devamı geçti.")


def dene(d,bas):
    ts=range(bas,bas+SATIR)
    once=ilk.kodla(d)
    ev,teh,kes=map(np.stack,zip(*(ortam(t) for t in ts)))
    sular=np.zeros((SATIR,SON),bool)
    for j,t in enumerate(ts):
        a=dunya(d,t)
        for i in range(SON):
            sular[j,i]=su.tur(a)[2]
    denetle(ts,ev,teh,kes,sular)
    for k,ad in enumerate(("iki koşul","çelişki ve koşul","rastgele eşleme")):
        print(bas,ad)
        m=baslat(ts)
        i=0
        for n,isim in ((EGIT,"alışma"),(64,"ilk görüş"),(512,"karma"),(128,"güvenli ilk"),(768,"güvenli orta"),(128,"güvenli son")):
            v=np.zeros((SATIR,len(AD),4),dtype=np.int64)
            for _ in range(n):
                v+=hamle(m,ev,teh,kes,sular,i,k)
                i+=1
            a=v.sum(0)
            print(isim,"| ölüm / hasar / gereksiz korunma / engellenen")
            for j,kol in enumerate(AD):
                print(kol,*a[j])
            if isim=="ilk görüş":
                risk=(a[:,1]+a[:,3])
                if not np.all(risk==risk[0]):
                    raise AssertionError("Olaylar farklı")
                # Ağa karşı en düşük kayıplı tablo veya basit tahminci.
                maliyet=6*v[:,:,1]+v[:,:,2]+v[:,:,3]
                j=2+np.argmin(maliyet[:,2:5].sum(0))
                fark=maliyet[:,j]-maliyet[:,5]
                print("En iyi küçük model",AD[j],"maliyet",maliyet[:,j].sum(),"ağ",maliyet[:,5].sum(),
                      "ağ daha iyi/eşit/kötü",sum(fark>0),sum(fark==0),sum(fark<0))
    if once!=ilk.kodla(d):
        raise AssertionError("Başlangıç değişti")


if __name__=="__main__":
    p=argparse.ArgumentParser(description="004 · Geçici tehlike öğrenme deneyi")
    p.add_argument("--kayit",type=Path)
    p.add_argument("--grup",type=int,choices=(1,2),default=1)
    a=p.parse_args()
    if a.kayit:
        d=ilk.oku(a.kayit)
    else:
        d=ilk.yeni()
        for _ in range(4096):
            ilk.adim(d)
    dene(d,41000 if a.grup==1 else 42000)
