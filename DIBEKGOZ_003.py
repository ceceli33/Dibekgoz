"""Dibekgoz 003 · Değişim işareti. Python 3.10+, yalnız DIBEKGOZ_001.py gerekir.
Kişisel kayda yazmaz. Komutlar ve deney sınırları README.md içindedir.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import DIBEKGOZ_001 as ilk

KOLLAR = ("iz", "isaret", "birlikte", "karisik", "gecikmis")
N, ALISMA, OLCUM = 64, 512, 1024


def basla(yol):
    if yol is not None:
        return ilk.oku(yol)
    d = ilk.yeni()
    for _ in range(4096):
        ilk.adim(d)
    return d


def kur(kayit, t, kol):
    d = deepcopy(kayit)
    b, o = d["birey"], d["ortam"]
    b.update(akim=300000+t, iz=0)
    o.update(akim=400000+t, oran=50, enerji=12, olum=0)
    o["su"] = ilk.cek(o,"akim",2)
    # Eski 5 satır korunur. İki işaret için dörder yeni durum, ilk tur ortak.
    if kol != "iz":
        b["tablo"].extend([[[0,0],[0,0]] for _ in range(8)])
    return dict(bicim="Dibekgoz-003-deney/1", d=d, kol=kol,
                cevre=dict(akim=500000+t, ters=t%2, eski=0))


def baglam(iz, simge, kol):
    if kol == "iz" or iz == 0:
        return iz
    if kol == "isaret":
        return 5 + simge
    return 4 + iz + 4*simge


def tur(x):
    b, o = x["d"]["birey"], x["d"]["ortam"]
    c, kol = x["cevre"], x["kol"]
    # Sıra: işaret belirir, seçim yapılır, gizli değişim gerçekleşir, sonuç gelir.
    degisim = ilk.cek(o,"akim",100) < 50
    simge = int(degisim) ^ c["ters"] ^ int(ilk.cek(c,"akim",100)<10)
    bagimsiz = ilk.cek(c,"akim",2)
    girdi = bagimsiz if kol=="karisik" else c["eski"] if kol=="gecikmis" else simge
    c["eski"] = simge
    # Seçiciye yalnız birey durumu verilir. Doğru yön ve işaret anlamı gizli.
    b["iz"] = baglam(b["iz"],girdi,kol)
    yon = ilk.sec(b,"ogren")
    o["su"] ^= int(degisim)
    su = int(yon==o["su"])
    ilk.ogren(b,yon,su,"ogren")
    o["adim"] += 1
    o["enerji"] = min(12,o["enerji"]+(1 if su else -2))
    if o["enerji"] <= 0:
        o["olum"] += 1
        o["enerji"] = 12
    return yon,su


def donus(x,t):
    # İşaret kaldırılır. 001'in eski satırlarına geri yönlendirme açıkça tasarlanmıştır.
    d = deepcopy(x["d"])
    o, b = d["ortam"],d["birey"]
    o.update(akim=600000+t,oran=10,enerji=12,olum=0)
    o["su"] = ilk.cek(o,"akim",2)
    b.update(iz=0,akim=700000+t)
    return sum(ilk.adim(d)[1] for _ in range(OLCUM))


def kos(d,t,kol):
    x = kur(d,t,kol)
    o = x["d"]["ortam"]
    erken = sum(tur(x)[1] for _ in range(16))
    for _ in range(ALISMA-16):
        tur(x)
    once = o["olum"]
    iyi = sum(tur(x)[1] for _ in range(OLCUM))
    return erken,iyi,o["olum"]-once,donus(x,t),once


def kontrol(d):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/"gecici.json"
        for kol in KOLLAR:
            x = kur(d,111,kol)
            for _ in range(317):
                tur(x)
            p.write_bytes(ilk.kodla(x))
            y = json.loads(p.read_bytes())
            for _ in range(1024):
                if tur(x)!=tur(y) or x!=y:
                    raise AssertionError("Devam ayrıştı")
        kollar = [kur(d,222,k) for k in KOLLAR]
        for _ in range(1000):
            for x in kollar:
                tur(x)
            if len({(x["d"]["ortam"]["su"],x["cevre"]["eski"]) for x in kollar})!=1:
                raise AssertionError("Ortamlar ayrıştı")
    print("Durdurma, devam ve ortam eşlemesi geçti.")


def dene(d):
    once = ilk.kodla(d)
    kontrol(d)
    for bas in (0,1000):
        print("Akışlar",bas,"–",bas+N-1,"| ilk 16 % | su % | iki anlam % | ölüm | 001 dönüş % | alışma ölümü")
        puan = {}
        for kol in KOLLAR:
            v = [kos(d,t,kol) for t in range(bas,bas+N)]
            erken, su, olum, geri, alisma = map(sum,zip(*v))
            oran = 100*su/(N*OLCUM)
            kutup = [200*sum(a[1] for a in v[j::2])/(N*OLCUM) for j in (0,1)]
            don = 100*geri/(N*OLCUM)
            puan[kol] = oran,min(kutup),olum,don
            print(f"{kol:10} {100*erken/(16*N):6.2f} {oran:6.2f} {kutup[0]:6.2f} {kutup[1]:6.2f} {olum:5} {don:6.2f} {alisma:5}")
        oran,az,olum,don = puan["birlikte"]
        # Her panel ayrı geçmeli. Ölüm sınırı 1024 ölçüm kararında akış başına 0,25.
        ok = (az >= 80 and oran-max(puan[k][0] for k in KOLLAR if k!="birlikte") >= 20
              and olum/N <= .25 and don>=85.95
              and all(abs(puan[k][0]-50)<=3 for k in KOLLAR if k!="birlikte"))
        print("Panel", "GEÇTİ" if ok else "GEÇMEDİ")
    if ilk.kodla(d)!=once:
        raise AssertionError("Başlangıç değişti")


if __name__=="__main__":
    p=argparse.ArgumentParser(description="003 · Geçici deney")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    dene(basla(p.parse_args().kayit))
