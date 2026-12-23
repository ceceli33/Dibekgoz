"""Dibekgoz 002 · Geçici deneme. 001 dosyasıyla aynı klasörde çalışır.
Kişisel kayda yazmaz. Python 3.10 ve üzeri. Ek paket gerekmez.
"""
import argparse
from copy import deepcopy
from pathlib import Path
import DIBEKGOZ_001 as temel

KOLLAR = ("yalın", "bekle", "üzerine", "ilk", "son", "sabit", "öğren")
N = 64
ALISMA = 512
OLCUM = 1024


def baslangic(yol):
    if yol is not None:
        return temel.oku(yol)
    d = temel.yeni()
    for _ in range(4096):
        temel.adim(d)
    return d


def kapidan_sec(kapi):
    # İki kanalın adından başka işaret yok. İki seçimden yalnız biri yazılır.
    # Geri bildirim bir sonraki su kararının sonucudur.
    a, b = kapi["sayac"]
    if min(a[1], b[1]) < 8:
        return int(b[1] < a[1])
    fark = (a[0]+1)*(b[1]+2) - (b[0]+1)*(a[1]+2)
    if temel.cek(kapi, "akim", 20) == 0 or fark == 0:
        return temel.cek(kapi, "akim", 2)
    return int(fark < 0)


def kos(kayit, kol, t, oran=10):
    # İlk iki kol doğrudan 001. Diğerlerinde yeni gözlem yazma düzeni denenir.
    d = deepcopy(kayit)
    b, o = d["birey"], d["ortam"]
    o.update(akim=80000+t, oran=oran, enerji=12, olum=0)
    o["su"] = temel.cek(o, "akim", 2)
    b.update(akim=90000+t, iz=0)
    g = dict(akim=100000+t)
    kapi = dict(akim=110000+t, sayac=[[0, 0], [0, 0]])
    guvenilir = t % 2
    onceki = None
    iyi = dogru = erken = 0
    for i in range(ALISMA + OLCUM):
        if i == ALISMA:
            o.update(enerji=12, olum=0)
        yon, su, _ = temel.adim(d)
        if i >= ALISMA:
            iyi += su
        if onceki is not None:
            s = kapi["sayac"][onceki]
            s[0] += su
            s[1] += 1
            if i >= ALISMA:
                dogru += int(onceki == guvenilir)
            elif i <= 16:
                erken += int(onceki == guvenilir)
        # Aynı yön, iki sonuç bildirimi. Sahte sonuç bağımsız bir yazı tura.
        # Gürültü ve sıra ayrı akıştan gelir, suyun yönünü etkilemez.
        sahte = 1 + 2*yon + temel.cek(g, "akim", 2)
        ilk = temel.cek(g, "akim", 2)
        if kol == "yalın":
            continue
        if kol == "bekle":
            # İlgisiz algı var. 001'de su eylemi yoksa bellek yazımı da yok.
            # Bu adımda su değişmez, enerji harcanmaz.
            _ = sahte
            continue
        if kol == "üzerine":
            b["iz"] = sahte
            continue
        # 001'deki sayım güncellemesi korunur. Yalnız sonraki bağlam değişir.
        # Kapı ham sonuçlara ve güvenilir kanal numarasına erişemez.
        if kol == "öğren":
            secim = kapidan_sec(kapi)
        elif kol == "sabit":
            secim = 0
        else:
            secim = ilk if kol == "ilk" else 1-ilk
        gercek = 1 + 2*yon + su
        b["iz"] = gercek if secim == guvenilir else sahte
        onceki = secim
    return iyi, o["olum"], dogru, erken, d, kapi


def geri_donus(satir):
    # İki kolu daha önce kullanılmamış aynı 64 akışta karşılaştır.
    toplam = 0
    for t, sat in enumerate(satir):
        d = deepcopy(sat[4])
        o = d["ortam"]
        o.update(akim=130000+t, enerji=12, olum=0)
        o["su"] = temel.cek(o, "akim", 2)
        d["birey"].update(akim=140000+t, iz=0)
        for _ in range(OLCUM):
            toplam += temel.adim(d)[1]
    return 100*toplam/(N*OLCUM)


def dene(d):
    once = temel.kodla(d)
    sonuc = {}
    for oran in (10, 50):
        print("Değişim", oran, "% | su % | ölüm ortalaması | güvenilir kanalı seçme % (ilk 16 / ölçüm)")
        for kol in KOLLAR:
            if oran == 50 and kol != "öğren":
                continue
            satir = [kos(d, kol, t, oran) for t in range(N)]
            su = 100*sum(x[0] for x in satir)/(N*OLCUM)
            olum = sum(x[1] for x in satir)/N
            kanal = 100*sum(x[2] for x in satir)/(N*OLCUM)
            erken = 100*sum(x[3] for x in satir)/(N*16)
            sonuc[oran, kol] = su, kanal
            ek = f"{erken:.2f} / {kanal:.2f}" if kol in ("ilk","son","sabit","öğren") else "—"
            print(f"{kol:10} {su:6.2f} {olum:7.2f}  {ek}")
            if kol == "yalın":
                ilk = satir
            if kol == "bekle" and satir != ilk:
                raise AssertionError("Boş bekleme bireyi değiştirdi.")
            if kol == "öğren" and oran == 10:
                kontrol = geri_donus(ilk)
                donus = geri_donus(satir)
                print(f"001 geri dönüş, yalnız 001 %{kontrol:.2f}, seçici sonrası %{donus:.2f}")
                for k in (0,1):
                    print("Güvenilir kanal",k,"iken su %",round(200*sum(x[0] for x in satir[k::2])/(N*OLCUM),2))
    if once != temel.kodla(d):
        raise AssertionError("Başlangıç kaydı değişti.")
    su, kanal = sonuc[10,"öğren"]
    ok = (donus >= kontrol-2 and su >= 80 and kanal >= 90
          and su >= 10+max(sonuc[10,k][0] for k in ("ilk","son","sabit"))
          and abs(sonuc[50,"öğren"][0]-50) <= 3)
    print("002 geçici ölçütü", "GEÇTİ" if ok else "GEÇMEDİ")
    return ok


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Geçici deney. Kayıt yazılmaz.")
    p.add_argument("--kayit", type=Path, help="İsteğe bağlı, yalnız okunan 001 kaydı")
    a = p.parse_args()
    if not dene(baslangic(a.kayit)):
        raise SystemExit(1)
