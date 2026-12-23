"""002B · Kaynak yer değiştirirse. Yalnız geçici deney, kişisel dosyaya yazmaz.
001 ve 002 ile aynı dizinde Python 3.10+ ile çalıştırın.
"""
import argparse
import hashlib
import json
import tempfile
from copy import deepcopy
from pathlib import Path
import DIBEKGOZ_001 as taban
import DIBEKGOZ_002 as iki

BICIM = "Dibekgoz-002B-deney/1"
N = 64
PENCERE = (16, 64, 256, 1024)


def hazirla(kayit, t, kol, degisim, oran=10):
    d = deepcopy(kayit)
    o = d["ortam"]
    o.update(akim=80000+t, oran=oran, enerji=12, olum=0)
    o["su"] = taban.cek(o, "akim", 2)
    d["birey"].update(akim=90000+t, iz=0)
    return dict(bicim=BICIM, durum=d, gurultu=dict(akim=100000+t),
                kaynak=t%2, degisim=degisim, tur=0,
                kapi=dict(akim=110000+t, sayac=[[0,0],[0,0]],
                          kol=kol, son=None, yuk=0))


def sec(k, su):
    # Tek geri bildirim, önceki seçimin ardından su bulunup bulunmadığı.
    son = k["son"]
    if son is not None:
        s = k["sayac"][son]
        s[0] += su
        s[1] += 1
    if k["kol"] == "birikim":
        return iki.kapidan_sec(k)
    if k["kol"] == "kisa":
        # 32 denemede o kanaldaki eski kanıtın etkisini yaklaşık yarıya indir.
        if son is not None and s[1] >= 32:
            s[:] = [(s[0]+1)//2, s[1]//2]
        return iki.kapidan_sec(k)
    if son is None:
        return taban.cek(k, "akim", 2)
    if k["kol"] == "tek":
        return son if su else 1-son
    if k["kol"] != "yuk":
        raise ValueError("Bilinmeyen yöntem")
    # +1 ve -2 enerji sonuçlarından biriken kayıp. Kanal adı veya takvim yok.
    k["yuk"] = max(0, k["yuk"] + (-1 if su else 2))
    if k["yuk"] >= 7:
        k["yuk"] = 0
        return 1-son
    return son


def tur(x):
    d, k = x["durum"], x["kapi"]
    # Su, bir önceki bildirimin sonucudur. Değişim bu turun bildiriminden başlar.
    yon, su, _ = taban.adim(d)
    if x["tur"] == x["degisim"]:
        x["kaynak"] ^= 1
    sahte = taban.cek(x["gurultu"], "akim", 2)
    taban.cek(x["gurultu"], "akim", 2)  # 002 ile aynı akışta sunum sırası
    kanal = sec(k, su)
    dogru = kanal == x["kaynak"]
    d["birey"]["iz"] = 1 + 2*yon + (su if dogru else sahte)
    k["son"] = kanal
    x["tur"] += 1
    return dogru, su


def kos(d, t, kol, deney):
    an = 1024 if deney != "farkli" else 600 + (t*73 % 800)
    x = hazirla(d,t,kol,-1 if deney == "sabit" else an,
                50 if deney == "bagimsiz" else 10)
    for _ in range(an):
        tur(x)
    # Hiçbir sayaç, enerji veya iz sıfırlanmaz.
    dogru, _ = tur(x)
    o = x["durum"]["ortam"]
    once = o["olum"]
    guven = iyi = 0
    olcum = []
    tani = [0,0,0,0]
    for i in range(1,1025):
        guven += dogru
        guven_once = dogru
        kayip = o["olum"]
        dogru, su = tur(x)
        if deney == "sabit":
            # Dış gözlem: kararda kullanılan kanal ve yeni seçilen kanal ayrı.
            tani[0] += int(o["olum"] > kayip)
            tani[1] += int(not guven_once and o["olum"] > kayip)
            tani[2] += int(guven_once and not dogru)
            tani[3] += int(guven_once and not dogru and o["enerji"] <= 5)
        iyi += su
        if i in PENCERE:
            olcum.append((guven/i, iyi/i, o["olum"]-once))
    return olcum, x["durum"], tani


def denetle(d):
    # Eski seçicinin geçişlerini 002 ile çapraz denetle.
    for t in (0,1,5):
        x = hazirla(d,t,"birikim",-1)
        for i in range(1536):
            if i == 512:
                x["durum"]["ortam"].update(enerji=12, olum=0)
            tur(x)
        eski = iki.kos(d,"öğren",t)
        if eski[4] != x["durum"] or any(x["kapi"][a]!=v for a,v in eski[5].items()):
            raise AssertionError("002 ile uyuşmuyor")
    with tempfile.TemporaryDirectory() as gecici:
        p = Path(gecici)/"durum.json"
        for kol in ("birikim","kisa","tek","yuk"):
            x = hazirla(d,9,kol,1024)
            for _ in range(1024):
                tur(x)
            # Değişimden hemen önce, geri bildirim bekleyen seçimle birlikte.
            veri = taban.kodla(x)
            p.write_bytes(veri)
            y = json.loads(p.read_bytes())
            if hashlib.sha256(taban.kodla(y)).digest() != hashlib.sha256(veri).digest():
                raise AssertionError("Serileştirme hatası")
            for _ in range(1024):
                if tur(x) != tur(y) or x != y:
                    raise AssertionError("Devam ayrıştı")
    print("002 karşılaştırması ve geçici kayıttan devam geçti.")


def dene(d):
    denetle(d)
    ozet = {}
    for deney in ("degisim","sabit","farkli","bagimsiz"):
        print(deney, "| ilk 16, 64, 256 ve 1024 için kanal/su yüzdesi | ölüm | 001 dönüş")
        for kol in ("birikim","kisa","tek","yuk"):
            bas = 0 if deney in ("degisim","sabit") else 128 if deney == "farkli" else 256
            r = [kos(d,t,kol,deney) for t in range(bas,bas+N)]
            v = [[sum(a[i][j] for a,_,_ in r)/N for j in range(3)] for i in range(4)]
            donus = iki.geri_donus([(None,)*4+(s,) for _,s,_ in r]) if deney=="degisim" else None
            if deney == "sabit":
                print("Toplam ölüm, yanlış kanaldayken ölüm, güvenilirden ayrılma, enerji 5 veya altındayken ayrılma",
                      [sum(z[i] for _,_,z in r) for i in range(4)])
            ozet[deney,kol] = v,donus
            print(f"{kol:10}", " ".join(f"{a*100:5.1f}/{b*100:4.1f}" for a,b,_ in v),
                  f"{v[-1][2]:6.2f}", "—" if donus is None else f"{donus:.2f}")
    for kol in ("birikim","kisa","tek","yuk"):
        # Değişik zamanlı ve sabit zamanlı geçişte aynı eşikler.
        ok = all(ozet[e,kol][0][2][0] >= .9 and ozet[e,kol][0][2][1] >= .80
                 for e in ("degisim","farkli"))
        ok &= ozet["sabit",kol][0][-1][1] >= .85
        ok &= abs(ozet["bagimsiz",kol][0][-1][1]-.50) <= .03
        ok &= ozet["degisim",kol][1] >= 85.95
        print(kol, "GEÇTİ" if ok else "GEÇMEDİ")


if __name__=="__main__":
    p = argparse.ArgumentParser(description="002B geçici uyum denemesi")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    dene(iki.baslangic(p.parse_args().kayit))
