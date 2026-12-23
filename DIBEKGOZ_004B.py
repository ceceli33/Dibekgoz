"""004B · Ağın içinde kalıcı ilişki ve değişken risk. 001, 003D, 004 ve NumPy.
Kişisel dosya yalnız okunur. Değerlendirici dışında eski tehlike etiketleri yoktur.
"""
import argparse
from pathlib import Path
import tempfile
import numpy as np
import DIBEKGOZ_004 as r

AD=("004","çift","ağ+iç","ağ+çift","ağ+çift+iç","çift+iç")
IC=np.array([False,False,True,False,True,True])
CIFT=np.array([False,True,False,True,True,True])
AG=np.array([True,False,True,True,True,False])
BAS=r.SON-1024


def kur(ts):
    m=r.baslat(ts)
    # Her yaşamda aynı ilk ağırlıklardan, birbirinden bağımsız altı yol.
    a={k:np.repeat(m[k][:,None],len(AD),axis=1) for k in ("w","b","v","c")}
    a["c"][:,1]=0.
    a["u"]=np.zeros((len(ts),len(AD),37))
    a["u"][:,[1,5],-1]=-2.4
    a["g"]=np.ones((len(ts),len(AD)))
    a["e"]=np.full((len(ts),len(AD)),12)
    return a


def tahmin(a,olay):
    x,z=r.X[olay],r.Z[olay]
    h=np.tanh(np.einsum('bi,bkij->bkj',x,a["w"])+a["b"])
    logit=((a["v"]*h).sum(2)+a["c"])*AG+np.einsum('bi,bki->bk',z,a["u"])*CIFT
    bag=r.lojit(logit)
    return bag*a["g"],bag,(x,z,h)


def guncelle(a,ara,p,bag,acik,hasar):
    # Çıktı p = ilişki olasılığı × bir önceki turdan gelen geçerlilik.
    # İlişki logitine ikili çapraz entropinin negatif türevi.
    x,z,h=ara
    hata=hasar-acik*p
    hata*=np.where(IC,(1-bag)/np.maximum(1-p,1e-12),1.)
    dv=.08*hata*AG
    dh=dv[:,:,None]*a["v"]*(1-h*h)
    a["w"]+=np.einsum('bi,bkj->bkij',x,dh)
    a["b"]+=dh
    a["v"]+=dv[:,:,None]*h
    a["c"]+=dv
    a["u"]+=np.einsum('bi,bk->bki',z,.045*hata*CIFT)
    # İç durum: yalnız yaşanan hasar ve ilişkiyle çelişen açık deneyim etkiler.
    # 0,8 ve 0,3 tasarım katsayıları. Dünya saati ve evre bilgisi alınmaz.
    g=a["g"]
    g+=IC*(.8*hasar*(1-g)-.3*(acik & ~hasar)*bag**2*g)
    np.clip(g,.01,1.,out=g)


def adim(a,olay,kesif,su,tehlike):
    p,bag,ara=tahmin(a,olay)
    koru=(p>1/6)&~kesif[:,None]
    hasar=(~koru)&tehlike[:,None]
    guncelle(a,ara,p,bag,~koru,hasar)
    e=a["e"]
    e[:]=np.minimum(12,e+np.where(su[:,None],1,-2)-koru-6*hasar)
    olum=e<=0
    e[olum]=12
    return np.stack((olum,hasar,koru&~tehlike[:,None],koru&tehlike[:,None]),axis=2)


def tanila(a,etiket):
    # Puanlayıcı 256 olası girdiyi tarar. Ağı güncellemez.
    bag=np.stack([tahmin(a,np.full(len(etiket),i))[1] for i in range(256)],axis=1)
    ar=[]
    for j in range(len(AD)):
        b=bag[:,:,j]
        tehlike=b[etiket].reshape(len(b),64)
        temiz=b[~etiket].reshape(len(b),192)
        fark=tehlike[:,:,None]-temiz[:,None,:]
        ar.append([float(z) for z in ((fark>0).mean()+.5*(fark==0).mean(),
                   tehlike.mean(),temiz.mean(),a["g"][:,j].mean(),
                   (tehlike*a["g"][:,j,None]>1/6).mean())])
    return ar


def ortam(ts,d):
    ev,teh,kes=map(np.stack,zip(*(r.ortam(t) for t in ts)))
    ek=[]
    su=np.zeros((len(ts),r.SON+512),bool)
    for j,t in enumerate(ts):
        w=r.dunya(d,t)
        for i in range(su.shape[1]):
            su[j,i]=r.su.tur(w)[2]
        rng=np.random.default_rng(1000000+t)
        ek.append((np.concatenate([rng.permutation(256) for _ in range(2)]),
                   rng.integers(0,16,512)==0))
    e,k=map(np.stack,zip(*ek))
    return np.hstack((ev,e)),teh,np.hstack((kes,k)),su


def denetle(ts,ev,teh,kes,su):
    a=kur(ts[:1])
    def oyna(m,i):
        olay=ev[:1,i]
        t=teh[:1,1,olay[0]] if i<BAS or i>=r.SON else np.zeros(1,bool)
        return adim(m,olay,kes[:1,i],su[:1,i],t)
    for i in range(BAS+512):
        oyna(a,i)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"risk.npz"
        np.savez(p,**a)
        with np.load(p,allow_pickle=False) as z:
            b={k:z[k] for k in z.files}
        for i in range(BAS+512,r.SON+512):
            if not np.array_equal(oyna(a,i),oyna(b,i)):
                raise AssertionError("Devam ayrıştı")
        if not all(np.array_equal(a[k],b[k]) for k in a):
            raise AssertionError("Ağırlıklar ayrıştı")
    p,bag,ara=tahmin(a,ev[:1,0])
    guncelle(a,ara,p,bag,np.zeros_like(p,bool),np.zeros_like(p,bool))
    if not all(np.array_equal(a[k],b[k]) for k in a):
        raise AssertionError("Kapalı geri bildirimde güncelleme")
    print("Risk durumundan 1024 adım devam ve geri bildirim denetimi geçti.")


def dene(d,grup):
    bas=41000+1000*(grup-1)
    ts=range(bas,bas+64)
    ev,teh,kes,su=ortam(ts,d)
    denetle(ts,ev,teh,kes,su)
    print(AD,"| ölüm, hasar, gereksiz korunma, önlenen")
    for k in range(3):
        a=kur(ts)
        i=0
        for isim,n in (("alışma",r.EGIT),("ilk",64),("karma",512),("güvenli1",128),
                       ("güvenli2",768),("güvenli3",128),("dönüş1",64),("dönüş2",384),("dönüş3",64)):
            v=np.zeros((64,len(AD),4),int)
            for _ in range(n):
                o=ev[:,i]
                zarar=teh[np.arange(64),k,o] if i<BAS or i>=r.SON else np.zeros(64,bool)
                v+=adim(a,o,kes[:,i],su[:,i],zarar)
                i+=1
            print("SON",k,isim,v.sum(0).tolist(),flush=True)
            if i in (BAS,r.SON):
                print("TANI",k,i,tanila(a,teh[:,k]))
            if k==1 and isim in ("ilk","dönüş1"):
                print("AĞA_KIYAS",isim,[(int((v[:,j,1]<v[:,0,1]).sum()),int((v[:,j,1]>v[:,0,1]).sum())) for j in range(len(AD))])


if __name__=="__main__":
    p=argparse.ArgumentParser(description="004B · Geçici ağ deneyi")
    p.add_argument("--kayit",type=Path)
    p.add_argument("--grup",type=int,choices=(1,2,3),default=1)
    a=p.parse_args()
    if a.kayit:
        d=r.ilk.oku(a.kayit)
    else:
        d=r.ilk.yeni()
        for _ in range(4096):
            r.ilk.adim(d)
    dene(d,a.grup)
