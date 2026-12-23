"""003C · Aynı dünyada gürültü ve yorum hatası. Geçici CPU deneyi.
001, 003, 003B ve 003B_EK ile aynı klasörde çalışır. Kişisel kayda yazmaz.
"""
import argparse
from copy import deepcopy
from pathlib import Path
import DIBEKGOZ_003B_EK as ek
import DIBEKGOZ_003 as oyun


def tani(d):
    # Eski 003B ek koşusunu ve doğru anlamın dışarıdan verildiği kolu eşleştir.
    # Tanı kolunda yalnız karar öncesi yorum düzeltilir. İşaret gürültüsü sürer.
    for bas in (5000,12000):
        for p in ("sabit","donus"):
            son = [[0]*8 for _ in range(2)]
            for t in range(bas,bas+64):
                a = ek.kur(d,t,"uc")
                b = deepcopy(a)
                for i in range(3072):
                    if p=="donus" and i in (1024,2048):
                        for x in (a,b):
                            x["cevre"]["ters"] ^= 1
                    b["yorum"] = b["cevre"]["ters"]
                    hata = a["yorum"] != a["cevre"]["ters"]
                    oa,ob = a["d"]["ortam"],b["d"]["ortam"]
                    once = oa["olum"],ob["olum"]
                    sa,sb = ek.tur(a),ek.tur(b)
                    if a["cevre"]!=b["cevre"] or oa["su"]!=ob["su"] or (i and (sa!=sb)!=hata):
                        raise AssertionError("Eşleşme bozuldu")
                    if i<1024:
                        continue
                    kayip = oa["olum"]>once[0]
                    diger = ob["olum"]>once[1]
                    # Aynı turdaki kayıt eşliği tek başına ölüm nedeni göstermez.
                    z = son[i//1024-1]
                    for j,v in enumerate((kayip,diger,kayip and diger,hata,
                                           sa<sb,sa>sb,kayip and hata,not sb)):
                        z[j] += v
            print(bas,p,"ölüm / tanı ölümü / ortak tur / yanlış yorum / ek hata / telafi / son anda yanlış yorum / gürültü")
            print(*son,sep="\n")
            if bas==5000 and p=="sabit" and [v[0] for v in son]!=[10,1]:
                raise AssertionError("003B tekrar edilemedi")


def adim(x,kol):
    # 003B'den dünya, eylem ve geri bildirim aynen alınır.
    # Aşağıdaki kollar, kendi yorum kararını yalnız su sonucuyla verir.
    eski = x["yorum"]
    eski_gecis = x["gecis"]
    su = ek.tur(x)
    if kol=="birikim":
        return su
    x["yorum"] = eski
    x["kanit"] = 0
    x["gecis"] = eski_gecis
    if x["deniyor"]:
        # Yeni yorumu önce tek kararda dene. Başarısızsa eskisine dön.
        if not su:
            x["yorum"] ^= 1
        x["deniyor"] = False
        x["seri"] = 0
    else:
        x["seri"] = 0 if su else x["seri"]+1
        if x["seri"]==3:
            x["yorum"] ^= 1
            x["deniyor"] = kol=="deneme"
            x["seri"] = 0
    x["gecis"] += int(x["yorum"] != eski)
    return su


 
def kur(d,t):
    x = ek.kur(d,t,"uc")
    x.update(deniyor=False,seri=0,bicim="Dibekgoz-003C-deney/1")
    return x


def kos(d,t,p,kol):
    x = kur(d,t)
    o = x["d"]["ortam"]
    for _ in range(600+(t*73)%800 if p=="degisken" else 1024):
        adim(x,kol)
    toplam = []
    for j in range(2):
        if j and p=="degisken":
            for _ in range((t*97)%500):
                adim(x,kol)
        if p!="sabit":
            x["cevre"]["ters"] ^= 1
        once = o["olum"]
        iyi = 0
        v = []
        for i in range(1,1025):
            iyi += adim(x,kol)
            if i in (16,64,256,1024):
                v.append(100*iyi/i)
        toplam.append(v+[o["olum"]-once])
    return toplam,100*oyun.donus(x,t)/1024


def deney(d):
    for k in ("birikim","kalici","deneme"):
        ok = True
        for p,bas in (("sabit",13000),("donus",14000),("degisken",15000)):
            r = [kos(d,t,p,k) for t in range(bas,bas+64)]
            geri = sum(g for _,g in r)/64
            ok &= geri>=85.95
            print(k,p,"001 dönüş",round(geri,2))
            for j in (0,1):
                v = [sum(a[j][i] for a,_ in r)/64 for i in range(5)]
                print("  su %",*(f"{s:.2f}" for s in v[:4]),"ölüm",int(v[-1]*64))
                ok &= v[3]>=85 and (v[4]<=.10 if p=="sabit" else v[2]>=80 and v[4]<=.25)
        print(k,"GEÇTİ" if ok else "GEÇMEDİ")


def devam(d):
    import json
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        x = kur(d,17000)
        for _ in range(1024):
            adim(x,"deneme")
        x["cevre"]["ters"] ^= 1
        for _ in range(512):
            adim(x,"deneme")
            if x["deniyor"]:
                break
        if not x["deniyor"]:
            raise AssertionError("Deneme anı bulunamadı")
        p = Path(tmp)/"gecici.json"
        p.write_bytes(ek.ilk.kodla(x))
        y = json.loads(p.read_bytes())
        for _ in range(1024):
            if adim(x,"deneme")!=adim(y,"deneme") or x!=y:
                raise AssertionError("Devam ayrıştı")
    print("Bekleyen denemeden devam geçti.")


def tekrar(d):
    # Ek akışlarda eşikler aynı. Başarıyı ilk grupla birleştirme.
    for p,bas in (("sabit",18000),("donus",19000),("degisken",20000)):
        r = [kos(d,t,p,"deneme") for t in range(bas,bas+64)]
        print("Ek grup",p,"001 dönüş",round(sum(g for _,g in r)/64,2))
        for j in (0,1):
            v = [sum(a[j][i] for a,_ in r)/64 for i in range(5)]
            print("  su %",*(f"{s:.2f}" for s in v[:4]),"ölüm",int(v[-1]*64))


if __name__=="__main__":
    p = argparse.ArgumentParser(description="003C · Geçici deney")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    d = oyun.basla(p.parse_args().kayit)
    once = ek.ilk.kodla(d)
    devam(d)
    tani(d)
    deney(d)
    tekrar(d)
    if once != ek.ilk.kodla(d):
        raise AssertionError("Başlangıç değişti")
