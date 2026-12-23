"""003B · Değişen işaret ve geri dönüş. Python 3.10+, 001 ve 003 gerekir.
Kişisel kaydı yalnız okur. Tüm öğrenme geçici kopyalardadır.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import DIBEKGOZ_001 as ilk
import DIBEKGOZ_003 as oyun

KOLLAR = ("birikim", "yarila", "bos", "iki", "ters")
N = 64
PENCERE = (16, 64, 256, 1024)


def kur(d,t,kol):
    x = oyun.kur(d,t,"birlikte")
    x.update(bicim="Dibekgoz-003B-deney/1", yontem=kol, hata=0, gecis=0)
    if kol=="iki":
        x["yedek"] = deepcopy(x["d"]["birey"]["tablo"][5:])
    return x


def tur(x):
    b = x["d"]["birey"]
    eski = b["iz"]
    kol = x["yontem"]
    yon,su = oyun.tur(x)
    if kol=="yarila" and eski:
        satir = oyun.baglam(eski,x["cevre"]["eski"],"birlikte")
        for s in b["tablo"][satir]:
            if s[1]>=16:
                s[:] = [(s[0]+1)//2, s[1]//2]
    if kol in ("iki","bos","ters"):
        # Karardan sonra sadece başarı bitiyle çalışan kural. Dünya değişimini görmez.
        x["hata"] = 0 if su else x["hata"]+1
        if x["hata"] >= 3:
            if kol=="iki":
                b["tablo"][5:],x["yedek"] = x["yedek"],b["tablo"][5:]
            elif kol=="bos":
                b["tablo"][5:] = [[[0,0],[0,0]] for _ in range(8)]
            else:
                # Bu kıyas kolu işaretin iki değerinin yer değiştirebileceğini varsayar.
                b["tablo"][5:] = b["tablo"][9:13] + b["tablo"][5:9]
            x["gecis"] += 1
            x["hata"] = 0
    return yon,su


def parca(x):
    o = x["d"]["ortam"]
    once, g = o["olum"],x["gecis"]
    iyi = 0
    puan = []
    for i in range(1,1025):
        iyi += tur(x)[1]
        if i in PENCERE:
            puan.append(100*iyi/i)
    return puan+[o["olum"]-once,x["gecis"]-g]


def kos(d,t,kol,panel):
    x = kur(d,t,kol)
    # Geri dönüş aralığı için bekleme sadece dış ortamda belirlenir.
    sure = 1024 if panel!="degisken" else 600+(t*73)%800
    for _ in range(sure):
        tur(x)
    ilk_olum = x["d"]["ortam"]["olum"]
    if panel!="sabit":
        x["cevre"]["ters"] ^= 1
    a = parca(x)
    if panel=="degisken":
        for _ in range((t*97)%500):
            tur(x)
    if panel!="sabit":
        x["cevre"]["ters"] ^= 1
    b = parca(x)
    return a,b,100*oyun.donus(x,t)/1024,ilk_olum


def kontrol(d):
    a = oyun.kur(d,17,"birlikte")
    b = kur(d,17,"birikim")
    for _ in range(1536):
        if oyun.tur(a)!=tur(b) or a["d"]!=b["d"]:
            raise AssertionError("003 eşliği bozuldu")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/"durum.json"
        for k in KOLLAR:
            x = kur(d,19,k)
            for _ in range(1024):
                tur(x)
            x["cevre"]["ters"] ^= 1
            for _ in range(512):
                tur(x)
            p.write_bytes(ilk.kodla(x))
            y = json.loads(p.read_bytes())
            for i in range(1024):
                if i==512:
                    for z in (x,y):
                        z["cevre"]["ters"] ^= 1
                if tur(x)!=tur(y) or x!=y:
                    raise AssertionError("Geçici devam ayrıştı")
    print("003 eşliği ve değişim sırasında dosyadan devam geçti.")


def dene(d):
    ham = ilk.kodla(d)
    kontrol(d)
    for kol in KOLLAR:
        gecti = True
        for panel,bas in (("sabit",2000),("donus",3000),("degisken",4000)):
            veri = [kos(d,t,kol,panel) for t in range(bas,bas+N)]
            geri = sum(r[2] for r in veri)/N
            print(kol,panel,"| 001 dönüş",round(geri,2),"| alışma ölümü",sum(r[3] for r in veri))
            gecti &= geri>=85.95
            for j in range(2):
                v = [sum(r[j][i] for r in veri)/N for i in range(6)]
                print("  Dönem",j+1,"| su % 16/64/256/1024",*(f"{a:.2f}" for a in v[:4]),
                      "| toplam ölüm",int(v[4]*N),"| toplam geçiş",int(v[5]*N))
                # Sabitte akış başına 0,10, geçişlerde 0,25 ölüm üst sınırı.
                if panel=="sabit":
                    gecti &= v[3]>=85 and v[4]<=.10
                else:
                    gecti &= v[2]>=80 and v[3]>=85 and v[4]<=.25
        print(kol,"GEÇTİ" if gecti else "GEÇMEDİ")
    if ilk.kodla(d)!=ham:
        raise AssertionError("Başlangıç değişti")


if __name__=="__main__":
    p = argparse.ArgumentParser(description="003B · Geçici uyum ve geri dönüş")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    dene(oyun.basla(p.parse_args().kayit))
