"""Dibekgoz 002C · Enerji ve bildirim uyuşmazlığı. Yalnız geçici CPU deneyi.
001, 002, 002B dosyaları ile aynı klasörde. Kişisel durumu değiştirmez.
"""
import argparse
import json
import tempfile
from pathlib import Path
import DIBEKGOZ_001 as temel
import DIBEKGOZ_002 as iki
import DIBEKGOZ_002B as onceki

KOLLAR = ("birikim", "yuk", "temkin", "ayrim", "enerji")
PENCERE = (16, 64, 256, 1024)
N = 64


def kur(d, t, kol, an, oran):
    x = onceki.hazirla(d, t, kol, an, oran)
    x["bicim"] = "Dibekgoz-002C-deney/1"
    x["kapi"]["ayri"] = False
    return x


def sec(k, su, enerji):
    # Son su sonucu bir önceki bildirime aittir. Kaynak kimliği gizlidir.
    if k["kol"] in ("birikim","yuk"):
        return onceki.sec(k, su)
    son = k["son"]
    if son is None:
        return temel.cek(k, "akim", 2)
    if k["kol"] == "temkin":
        # Yük 7'ye ulaştığında düşük enerjide bir kez ek kayıp bekle.
        k["yuk"] = max(0, k["yuk"] + (-1 if su else 2))
        esik = 9 if enerji <= 5 else 7
    elif k["kol"] in ("ayrim", "enerji"):
        # Eşit bildirimler kanal kimliğini ayırt ettirmez.
        if not k["ayri"]:
            return son
        k["yuk"] = max(0, k["yuk"] + (-1 if su else 1))
        esik = 1 if k["kol"] == "enerji" and enerji <= 5 else 2
    else:
        raise ValueError("Bilinmeyen kol")
    if k["yuk"] >= esik:
        k["yuk"] = 0
        return 1-son
    return son


def tur(x):
    d, k = x["durum"], x["kapi"]
    yon, su, _ = temel.adim(d)
    if x["tur"] == x["degisim"]:
        x["kaynak"] ^= 1
    sahte = temel.cek(x["gurultu"], "akim", 2)
    temel.cek(x["gurultu"], "akim", 2)  # 002B ile eşlenmiş akış
    kanal = sec(k, su, d["ortam"]["enerji"] if k["kol"] in ("temkin","enerji") else None)
    mesaj = (su, sahte) if x["kaynak"] == 0 else (sahte, su)
    d["birey"]["iz"] = 1 + 2*yon + mesaj[kanal]
    k["son"] = kanal
    if k["kol"] in ("ayrim","enerji"):
        k["ayri"] = mesaj[0] != mesaj[1]
    x["tur"] += 1
    return kanal == x["kaynak"], su


def kos(d,t,kol,tip,adim=tur):
    an = 600+(t*73 % 800) if tip=="farkli" else 1024
    x = kur(d,t,kol,-1 if tip=="sabit" else an,50 if tip=="bagimsiz" else 10)
    for _ in range(an):
        adim(x)
    dogru,_ = adim(x)
    o = x["durum"]["ortam"]
    once = o["olum"]
    guven = iyi = 0
    seri = []
    for i in range(1,1025):
        guven += dogru
        dogru,su = adim(x)
        iyi += su
        if i in PENCERE:
            seri.append((guven/i,iyi/i,o["olum"]-once))
    return seri,x["durum"]


def denetle(d):
    for kol in ("birikim","yuk"):
        for t in (0,1):
            a,b = kos(d,t,kol,"degisim")
            if (a,b) != onceki.kos(d,t,kol,"degisim")[:2]:
                raise AssertionError("002B ayrıştı")
    with tempfile.TemporaryDirectory() as klasor:
        p = Path(klasor)/"gecici.json"
        for kol in KOLLAR:
            x = kur(d,9,kol,1024,10)
            for _ in range(1024):
                tur(x)
            p.write_bytes(temel.kodla(x))
            y = json.loads(p.read_bytes())
            for _ in range(1024):
                if tur(x) != tur(y) or x != y:
                    raise AssertionError("Duraklatma ayrıştı")
    print("002B eşlemesi ve geçici kayıttan devam geçti.")


def dene(d):
    denetle(d)
    durum = temel.kodla(d)
    sonuc = {}
    for tip,bas in (("sabit",400),("degisim",500),("farkli",600),("bagimsiz",700)):
        print(tip,"| kanal/su % (16,64,256,1024) | ölüm toplam | ölümlü akış | 001 dönüş %")
        for kol in KOLLAR:
            veri = [kos(d,t,kol,tip) for t in range(bas,bas+N)]
            v = [[sum(a[i][j] for a,_ in veri)/N for j in range(3)] for i in range(4)]
            olum = sum(a[-1][2] for a,_ in veri)
            kayip = sum(a[-1][2]>0 for a,_ in veri)
            geri = iki.geri_donus([(None,)*4+(b,) for _,b in veri]) if tip=="degisim" else None
            sonuc[tip,kol] = v, geri
            print(f"{kol:9}", " ".join(f"{a*100:5.1f}/{b*100:4.1f}" for a,b,_ in v),
                  olum,kayip,"—" if geri is None else f"{geri:.2f}")
    if durum != temel.kodla(d):
        raise AssertionError("Başlangıç değişti")
    for kol in KOLLAR:
        # Önceden seçilen pilot eşikleri. Ölüm, akış başına 1024 kararda hesaplanır.
        ok = all(sonuc[e,kol][0][2][0] >= .90 and sonuc[e,kol][0][2][1] >= .80
                 and sonuc[e,kol][0][-1][2] <= .25 for e in ("degisim","farkli"))
        sabit = sonuc["sabit",kol][0][-1]
        ok &= sabit[1] >= .85 and sabit[2] <= .10
        ok &= abs(sonuc["bagimsiz",kol][0][-1][1]-.50) <= .03
        ok &= sonuc["degisim",kol][1] >= 85.95
        print(kol,"GEÇTİ" if ok else "GEÇMEDİ")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="002C · Kişisel kayda yazılmaz")
    p.add_argument("--kayit",type=Path,help="İsteğe bağlı, yalnız okunan 001 dosyası")
    dene(iki.baslangic(p.parse_args().kayit))
