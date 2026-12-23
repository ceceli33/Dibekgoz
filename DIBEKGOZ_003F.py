"""003F · İşaret gürültüsü ile yön değişimini ayırma. Salt okunur 001 kaydı.
Python 3.10+, DIBEKGOZ_001.py ve DIBEKGOZ_003D.py ile birlikte kullanılır.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003D as d3

AD = ("003D","003C","hızlı","tek_aralık","iki_aralık","öğrenen")
MASKE = (1<<64)-1
N = 64


def kur(d,t,karma):
    x=d3.aktar(d)
    o,b=x["d"]["ortam"],x["d"]["birey"]
    o.update(akim=(2000000 if karma else 400000)+t,enerji=12,olum=0)
    o["su"]=ilk.cek(o,"akim",2)
    b.update(akim=(4000000 if karma else 300000)+t,iz=0)
    x["cevre"]["akim"]=(3000000 if karma else 500000)+t
    x["anlam"]=t%2
    x["sira"]=[(t+(-1 if t%8>=4 else 1)*j)%4 for j in range(4)]
    x.update(bicim="003F-deney/1",enerji=[12]*len(AD),
             izlem=dict(iz=0,n=0,kayip=[[0,0],[0,0]]))
    return x


def yorumla(m):
    # 69 bitlik iz, aynı 64 bitin bir ve beş adım öncekiyle farkını verir.
    z=m["iz"]
    n=min(64,max(0,m["n"]-5))
    maske=MASKE if n==64 else (1<<n)-1
    bir=((z^(z>>1))&maske).bit_count()
    bes=((z^(z>>5))&maske).bit_count()
    # En az 32 karşılaştırma. İlk kural yalnız kısa değişim oranına bakar.
    tek=int(n>=32 and 100*bir>=15*n)
    sinif=int(n>=32 and 100*(bes-bir)>=10*n)
    a,b=m["kayip"][sinif]
    return tek,sinif,int(b<a),bir,bes


def guncelle(m,etiket,oy,yavas,hizli):
    # Önceki karardan çıkarılan anlam oyu. Ortamın gizli durumuna erişim yok.
    m["iz"]=((m["iz"]<<1)|oy)&((1<<69)-1)
    m["n"]=min(69,m["n"]+1)
    maliyet=m["kayip"][etiket]
    for i,tahmin in enumerate((yavas,hizli)):
        maliyet[i]=(255*maliyet[i]+128)//256+256*int(tahmin!=oy)


def tur(x,tip):
    b,o=x["d"]["birey"],x["d"]["ortam"]
    s=x["secici"]
    m=x["izlem"]
    tek,iki,ogren,bir,bes=yorumla(m)
    k=s["tercih"]
    a=s["aday"]
    y,h=a[0][0],a[1][0]
    secimler=(k,0,1,tek,iki,ogren)
    yorum=[a[j][0] for j in secimler]
    # Dünya kararı yalnız değerlendirme için görünür. Tercihler çoktan kilitlendi.
    if tip=="karma":
        _,_,su,dayanak,yon=d3.tur(x)
    else:
        if tip in ("gurultu","degisim"):
            # İki ardışık oyun farklı olma olasılığı yaklaşık %18.
            g,r=(100,0) if tip=="gurultu" else (20,153)
            x["anlam"] ^= int(ilk.cek(x["cevre"],"akim",1000)<r)
            deg=int(ilk.cek(o,"akim",100)<50)
            simge=deg^x["anlam"]^int(ilk.cek(x["cevre"],"akim",1000)<g)
        else:
            deg=int(ilk.cek(o,"akim",100)<50)
            simge=deg^x["anlam"]^int(ilk.cek(x["cevre"],"akim",100)<10)
            ilk.cek(x["cevre"],"akim",2)
        yon,dayanak=d3.karar(b,s,simge)
        o["su"] ^= deg
        su=int(yon==o["su"])
        d3.guncelle(s,yon,dayanak,su)
        b["iz"]=1+2*yon+su
        o["adim"]+=1
        o["enerji"]=min(12,o["enerji"]+(1 if su else -2))
        if o["enerji"]<=0:
            o["olum"]+=1
            o["enerji"]=12
        x["zaman"]+=1
    # Her seçimin sonucunu tek doğru taraf varsayımıyla bireyin sonucundan çıkar.
    # Aynı geçmiş su yönü her kolda geri kazanıldığı için adaylar ortak yürür.
    if dayanak is not None:
        oy=yorum[0]^(1-su)
        guncelle(m,iki,oy,y,h)
    sonuc=[]
    for i,tahmin in enumerate(yorum):
        iyi=su if dayanak is None or tahmin==yorum[0] else 1-su
        e=min(12,x["enerji"][i]+(1 if iyi else -2))
        x["enerji"][i]=e if e>0 else 12
        sonuc.append((iyi,int(e<=0)))
    if x["enerji"][:3]!=[o["enerji"],a[0][4],a[1][4]]:
        raise AssertionError("Ortak akış denetimi başarısız")
    return sonuc,(tek,iki,ogren,bir,bes)


def panel(d,bas,tip):
    karma=tip=="karma"
    es=tip in ("gurultu","degisim")
    r=[[[0,0,0] for _ in AD]+[[0]*5] for _ in range(4 if karma else 1 if es else 2)]
    for t in range(bas,bas+N):
        x=kur(d,t,karma or es)
        if not karma:
            for _ in range(512 if es else 600+t*73%800 if tip=="degisken" else 1024):
                tur(x,tip)
        for j in (x["sira"] if karma else range(len(r))):
            if not karma and not es:
                if j and tip=="degisken":
                    for _ in range((t*97)%500):
                        tur(x,tip)
                if tip!="sabit":
                    x["anlam"]^=1
            z=r[j]
            for u in range(1024):
                v,tani=tur(x,tip)
                for i,(iyi,olum) in enumerate(v):
                    z[i][0]+=iyi
                    z[i][1]+=olum
                    if u<256:
                        z[i][2]+=iyi
                for i,q in enumerate(tani):
                    z[-1][i]+=q
    print(tip,bas,"ölüm/su %",AD)
    for j,z in enumerate(r):
        print(d3.AD[j] if karma else j+1,*[f"{b}/{100*a/(N*1024):.2f}" for a,b,_ in z[:-1]],
              "hızlı tercih ve fark oranları %",*[round(100*v/(N*1024*(64 if i>=3 else 1)),2) for i,v in enumerate(z[-1])])
    if karma:
        print("Toplam",[(sum(z[i][1] for z in r),round(100*sum(z[i][0] for z in r)/(N*4096),3)) for i in range(len(AD))])
    return r


def denetle(d):
    x=kur(d,30111,True)
    for _ in range(1000):
        tur(x,"karma")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"durum.json"
        p.write_bytes(ilk.kodla(x))
        y=json.loads(p.read_bytes())
        for _ in range(2048):
            if tur(x,"karma")!=tur(y,"karma") or x!=y:
                raise AssertionError("Devam ayrıştı")
    a,b=deepcopy(d),deepcopy(x["d"])
    for z in (a,b):
        z["birey"].update(iz=0,akim=888)
        z["ortam"].update(akim=456,su=1,enerji=12,olum=0)
    for _ in range(1024):
        if ilk.adim(a)!=ilk.adim(b):
            raise AssertionError("Eski tablo ayrıştı")
    print("Geçici devam ve 001 eşliği geçti.")


def dene(d,grup):
    if grup=="eski":
        eski=[panel(d,t,p) for t,p in ((13000,"sabit"),(14000,"donus"),(15000,"degisken"))]
        if [z[0][1] for r in eski for z in r]!=[3,4,13,8,17,15]:
            raise AssertionError("003D ayrıştı")
        for i,k in enumerate(AD):
            ok=all(z[i][0]>=.85*N*1024 and z[i][1]<=(6 if j==0 else 16)
                   and (j==0 or z[i][2]>=.8*N*256) for j,r in enumerate(eski) for z in r)
            print(k,"eski sınırlar",ok)
    elif grup=="es":
        for p in ("gurultu","degisim"):
            panel(d,32000,p)
    else:
        baslar={"ana":(21000,22000),"ek":(23000,24000),"yeni":(31000,33000)}[grup]
        for t in baslar:
            r=panel(d,t,"karma")
            once=sum(z[0][1] for z in r)
            if t in (21000,22000) and once!={21000:199,22000:178}[t]:
                raise AssertionError("003D ayrıştı")
            for i in (3,4,5):
                ok=sum(z[i][1] for z in r)<once and sum(z[i][0]-z[0][0] for z in r)>=-.0025*N*4096
                print(AD[i],"karma ölçüt",ok)


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003F · Geçici deney")
    p.add_argument("--kayit",type=Path)
    p.add_argument("--grup",choices=("ana","ek","yeni","eski","es","tumu"),default="tumu")
    a=p.parse_args()
    if a.kayit:
        d=ilk.oku(a.kayit)
    else:
        d=ilk.yeni()
        for _ in range(4096):
            ilk.adim(d)
    once=ilk.kodla(d)
    denetle(d)
    for g in (("ana","ek","yeni","eski","es") if a.grup=="tumu" else (a.grup,)):
        dene(d,g)
    if ilk.kodla(d)!=once:
        raise AssertionError("Başlangıç değişti")
