"""003D · Yaşanan sonuçla yöntem seçimi. Python 3.10+, yalnız 001 gerekir.
Kişisel dosyayı değiştirmez. Deney kopyası kayıt biçimi 001 ile uyumlu değildir.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import DIBEKGOZ_001 as ilk

# Üst üste hata eşiği ve geçici yorumun deneme süresi.
AYAR = [(3,1),(1,1),(2,1),(4,1),(5,1),(1,2),(2,2),(3,2),(4,2),(5,2)]
# Binde işaret gürültüsü ve binde işaret anlamı değişimi. Sadece dünya görür.
DUNYA = ((140,0),(20,120),(100,3),(50,60))
AD = ("sabit","hızlı","seyrek","orta")
N = 64
SURE = 1024


def aktar(d):
    # Önceki tablo ve rastgele akışlar aynen korunur. Kayda geri yazılmaz.
    return dict(bicim="Dibekgoz-003D-deney/1",d=deepcopy(d),anlam=0,
                cevre=dict(akim=900001),zaman=0,sira=[0,1,2,3],
                secici=dict(tercih=0,aday=[[0,0,0,0,12] for _ in AYAR]))


def yurut(a,ayar,dogru):
    # Adayın yalnızca kendi muhtemel seçiminden türetilen başarı biti.
    yorum,seri,kalan,puan,enerji = a
    enerji = min(12,enerji+(1 if dogru else -2))
    # Son hataların indirimli maliyeti. Her ölüm 12 ek hata değerinde.
    puan = (127*puan+64)//128 + 128*((1-dogru)+12*int(enerji<=0))
    if enerji<=0:
        enerji=12
    if kalan:
        if not dogru:
            yorum ^= 1
            kalan=0
        else:
            kalan-=1
    else:
        seri=0 if dogru else seri+1
        if seri>=ayar[0]:
            yorum ^= 1
            seri=0
            kalan=ayar[1]
    a[:] = yorum,seri,kalan,puan,enerji


def karar(b,s,isaret):
    # 003B ek deneyindeki iki yön varsayımı.
    if not b["iz"]:
        return ilk.cek(b,"akim",2),None
    yon,sonuc=divmod(b["iz"]-1,2)
    dayanak=yon ^ (1-sonuc) ^ isaret
    return dayanak ^ s["aday"][s["tercih"]][0],dayanak


def guncelle(s,yon,dayanak,su):
    for a,ayar in zip(s["aday"],AYAR):
        ayni = dayanak is None or yon==(dayanak ^ a[0])
        yurut(a,ayar,su if ayni else 1-su)
    # Eşitlikte mevcut tercihi sürdür. Yalnız sonraki turu etkiler.
    s["tercih"]=min(range(len(AYAR)),key=lambda i:(s["aday"][i][3],i!=s["tercih"]))


def tur(x):
    b,o=x["d"]["birey"],x["d"]["ortam"]
    s=x["secici"]
    p=x["sira"][(x["zaman"]//SURE)%4]
    gurultu,oran=DUNYA[p]
    x["anlam"] ^= int(ilk.cek(x["cevre"],"akim",1000)<oran)
    degisim=int(ilk.cek(o,"akim",100)<50)
    isaret=degisim ^ x["anlam"] ^ int(ilk.cek(x["cevre"],"akim",1000)<gurultu)
    tercih=s["tercih"]
    yon,dayanak=karar(b,s,isaret)
    o["su"] ^= degisim
    su=int(yon==o["su"])
    guncelle(s,yon,dayanak,su)
    b["iz"]=1+2*yon+su
    o["enerji"]=min(12,o["enerji"]+(1 if su else -2))
    if o["enerji"]<=0:
        o["olum"]+=1
        o["enerji"]=12
    o["adim"]+=1
    x["zaman"]+=1
    return p,tercih,su,dayanak,yon


def denetle(d):
    x=aktar(d)
    if x["d"]!=d:
        raise AssertionError("Aktarım ayrıştı")
    for _ in range(1001):
        tur(x)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"gecici.json"
        p.write_bytes(ilk.kodla(x))
        y=json.loads(p.read_bytes())
    for _ in range(2048):
        if tur(x)!=tur(y) or x!=y:
            raise AssertionError("Devam ayrıştı")
    # Dış denetim için kopyada önceki oyunu çalıştır.
    a,b=deepcopy(d),deepcopy(x["d"])
    b["birey"].update(iz=0,akim=888)
    a["birey"].update(iz=0,akim=888)
    for z in (a,b):
        z["ortam"].update(akim=456,su=1,enerji=12,olum=0)
    for _ in range(1024):
        if ilk.adim(a)!=ilk.adim(b):
            raise AssertionError("001 davranışı ayrıştı")
    print("Kopyada geçiş, 2048 adım devam ve 001 eşliği geçti. Geçici bayt",len(ilk.kodla(x)))


def panel(d,bas):
    # Her aday için aynı olaylarda sanal beden. Bireyin kararından sonra puanlanır.
    m=len(AYAR)
    say=[[[0,0] for _ in range(m+1)] for _ in DUNYA]
    kullanim=[[0]*m for _ in DUNYA]
    degisen=0
    for t in range(bas,bas+N):
        x=aktar(d)
        o=x["d"]["ortam"]
        o.update(akim=2000000+t,enerji=12,olum=0)
        o["su"]=ilk.cek(o,"akim",2)
        x["cevre"]["akim"]=3000000+t
        x["anlam"]=t%2
        x["d"]["birey"].update(akim=4000000+t,iz=0)
        # Dengeli başlangıç ve iki dolaşım yönü.
        x["sira"]=[(t+(-1 if t%8>=4 else 1)*j)%4 for j in range(4)]
        enerji=[12]*(m+1)
        for _ in range(4*SURE):
            s=x["secici"]
            yorum=[a[0] for a in s["aday"]]
            p,k,su,dayanak,yon=tur(x)
            degisen+=int(k!=s["tercih"])
            kullanim[p][k]+=1
            for i in range(m+1):
                hamle=yon if i==m or dayanak is None else dayanak^yorum[i]
                iyi=int(hamle==o["su"])
                say[p][i][0]+=iyi
                enerji[i]=min(12,enerji[i]+(1 if iyi else -2))
                if enerji[i]<=0:
                    enerji[i]=12
                    say[p][i][1]+=1
                if enerji[i]!=(o["enerji"] if i==m else s["aday"][i][4]):
                    raise AssertionError("Sanal beden ayrıştı")
    toplam=[[sum(r[i][j] for r in say) for j in (0,1)] for i in range(m+1)]
    print("Grup",bas,"| yöntem, su %, ölüm")
    for ad,(su,olum) in zip(AYAR+["seçici"],toplam):
        print(ad,round(100*su/(N*SURE*4),3),olum)
    for ad,r,h in zip(AD,say,kullanim):
        i=max(range(m),key=h.__getitem__)
        print(ad,"| en sık",AYAR[i],round(100*h[i]/(N*SURE),1),
              "| seçici ve 003C su %, ölüm",[(round(100*r[k][0]/(N*SURE),2),r[k][1]) for k in (m,0)])
    # Önce 003C'yi iki ölçüde aşma, ardından en iyi sabitlere karşı ayrı sınama.
    for etiket,rakip in (("003C",toplam[:1]),("en iyi sabitler",toplam[:-1])):
        ok=toplam[-1][0]>max(a for a,b in rakip) and toplam[-1][1]<min(b for a,b in rakip)
        print(etiket,"iki ölçüde üstünlük",ok)
    print("Akış başına ortalama tercih değişimi",degisen/N)


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003D · Yalnız geçici deneme")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 kaydı")
    yol=p.parse_args().kayit
    if yol:
        d=ilk.oku(yol)
    else:
        d=ilk.yeni()
        for _ in range(4096):
            ilk.adim(d)
    once=hashlib.sha256(ilk.kodla(d)).hexdigest()
    denetle(d)
    for bas in (21000,22000):
        panel(d,bas)
    if hashlib.sha256(ilk.kodla(d)).hexdigest()!=once:
        raise AssertionError("Başlangıç değişti")
