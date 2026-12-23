"""Dibekgoz 001 · İki su kaynağı · Python 3.10 ve üzeri · Ek paket gerekmez.
Varsayılan çalışma geçici denemedir. Kişisel kayıt için README'yi okuyun.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

BICIM = "Dibekgoz-001/1"
AD = "Dibekgoz_guncel.json"
MASKE = (1 << 64) - 1


def cek(d, ad, n):
    # SplitMix64. Ortam ve davranışın ayrı, taşınabilir tam sayı durumları var.
    x = d[ad] = (d[ad] + 0x9E3779B97F4A7C15) & MASKE
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASKE
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASKE
    return (x ^ (x >> 31)) % n


def yeni(tohum=230001, oran=10):
    ortam = dict(akim=tohum, enerji=12, oran=oran, adim=0, olum=0)
    ortam["su"] = cek(ortam, "akim", 2)
    # Her satır iki yöndeki [su sayısı, deneme sayısı] çiftlerini tutar.
    birey = dict(akim=tohum ^ 0xD1B54A32D192ED03, iz=0,
                 tablo=[[[0, 0], [0, 0]] for _ in range(5)])
    return dict(bicim=BICIM, ortam=ortam, birey=birey)


def sec(b, kip):
    # Bu işleve ortam, doğru yön, tur sayısı veya enerji verilmez.
    if kip == "sol":
        return 0
    if kip == "rastgele":
        return cek(b, "akim", 2)
    if kip == "hazir":
        if not b["iz"]:
            return cek(b, "akim", 2)
        yon, basari = divmod(b["iz"] - 1, 2)
        return yon if basari else 1 - yon
    sol, sag = b["tablo"][b["iz"]]
    # Her yönde bir başarı ve bir başarısızlık ön kabulü. Kesirleri tam sayıyla kıyasla.
    fark = (sol[0]+1)*(sag[1]+2) - (sag[0]+1)*(sol[1]+2)
    if cek(b, "akim", 20) == 0 or fark == 0:
        return cek(b, "akim", 2)
    return int(fark < 0)


def ogren(b, yon, su, kip):
    if kip in ("ogren", "izsiz", "sonucsuz"):
        sayac = b["tablo"][b["iz"]][yon]
        sayac[0] += su
        sayac[1] += 1
    # İzsiz kol da sonuçtan öğrenir, ancak her tur aynı satırı kullanır.
    b["iz"] = 0 if kip == "izsiz" else 1 + 2*yon + (0 if kip == "sonucsuz" else su)


def adim(d, kip="ogren"):
    o, b = d["ortam"], d["birey"]
    yon = sec(b, kip)
    su = int(yon == o["su"])
    ogren(b, yon, su, kip)
    o["adim"] += 1
    o["enerji"] = min(12, o["enerji"] + (1 if su else -2))
    if o["enerji"] <= 0:
        o["olum"] += 1
        o["enerji"] = 12  # Oyun içi yenilenme. Akış, iz ve öğrenme sürer.
    degisti = cek(o, "akim", 100) < o["oran"]
    o["su"] ^= int(degisti)
    return yon, su, degisti


def kodla(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def oku(yol):
    z = json.loads(yol.read_bytes())
    d = z["durum"]
    if z["ozet"] != hashlib.sha256(kodla(d)).hexdigest() or d["bicim"] != BICIM:
        raise ValueError("Kayıt bozuk veya biçim uyumsuz. Yeni birey oluşturulmadı.")
    o, b = d["ortam"], d["birey"]
    if not (o["oran"] == 10 and 1 <= o["enerji"] <= 12 and o["su"] in (0, 1)
            and 0 <= b["iz"] < 5 and len(b["tablo"]) == 5
            and all(len(r) == 2 for r in b["tablo"])
            and all(0 <= a <= n for r in b["tablo"] for a,n in r)
            and sum(n for r in b["tablo"] for _,n in r) == o["adim"]):
        raise ValueError("Durum alanları tutarsız.")
    return d


def yaz(yol, d):
    veri = kodla(dict(durum=d, ozet=hashlib.sha256(kodla(d)).hexdigest()))
    with tempfile.NamedTemporaryFile(dir=yol.parent, delete=False) as f:
        ara = Path(f.name)
        try:
            f.write(veri)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            ara.unlink(missing_ok=True)
            raise
    try:
        if oku(ara) != d:
            raise ValueError("Geçici kayıt doğrulanamadı.")
        os.replace(ara, yol)
        if oku(yol) != d:
            raise ValueError("Son kayıt doğrulanamadı.")
    finally:
        ara.unlink(missing_ok=True)


def ilerle(yol, dogum, adet):
    # Aynı klasörde iki yerel yazıcıyı engelle. Bulutta eşzamanlı oturum açmayın.
    kilit = yol.with_suffix(".kilit")
    with kilit.open("x") as f:
        try:
            if dogum and yol.exists():
                raise FileExistsError("Kayıt var. Doğum iptal edildi.")
            if not dogum and not yol.is_file():
                raise FileNotFoundError("Devam kaydı yok. Yeni birey oluşturulmadı.")
            d = yeni() if dogum else oku(yol)
            if dogum:
                yaz(yol, d)
            iyi = 0
            for i in range(1, adet+1):
                iyi += adim(d)[1]
                if i % 512 == 0 or i == adet:
                    yaz(yol, d)
            o = d["ortam"]
            print("Toplam adım", o["adim"], "| Bu oturumda su", iyi, "/", adet,
                  "| Enerji", o["enerji"], "| Toplam ölüm", o["olum"], "| Bayt", yol.stat().st_size)
        finally:
            kilit.unlink(missing_ok=True)


def devam_sinavi():
    with tempfile.TemporaryDirectory() as tmp:
        yol = Path(tmp)/AD
        a, b = yeni(17), yeni(17)
        for _ in range(317):
            adim(a)
            adim(b)
        yaz(yol, b)
        b = oku(yol)
        for _ in range(1024):
            if adim(a) != adim(b) or a != b:
                raise AssertionError("Devam ayrıştı.")
        z = json.loads(yol.read_bytes())
        z["durum"]["ortam"]["adim"] += 1
        yol.write_bytes(kodla(z))
        try:
            oku(yol)
        except ValueError:
            return
        raise AssertionError("Bozuk kayıt kabul edildi.")


def olc(kip, oran):
    # 64 bağımsız akış. İlk 512 tur alışma. Aynı dünyanın sonraki 1024 turu ölçülür.
    iyi = olum = hizli = degisim = yasam = 0
    for t in range(64000, 64064):
        d = yeni(t, oran)
        for _ in range(512):
            adim(d, kip)
        o = d["ortam"]
        o["enerji"] = 12
        once = o["olum"]
        bekle = 0
        for i in range(1024):
            _, su, degisti = adim(d, kip)
            iyi += su
            if bekle == 1:
                hizli += su
                degisim += 1
            # Değişimden sonraki ikinci seçim, arada başka değişim yoksa.
            bekle = 2 if degisti else max(0, bekle-1)
            if o["olum"] == once:
                yasam += 1
        olum += o["olum"] - once
    n = 64*1024
    return (100*iyi/n, (3*iyi-2*n)/n, olum/64, yasam/64, 100*hizli/degisim)


def deneme():
    devam_sinavi()
    print("Duraklatma ve 1024 adım devam eşit. Bozuk kayıt reddedildi.")
    adlar = dict(sol="Hep sol", rastgele="Rastgele", hazir="Hazır kural",
                 izsiz="İzsiz öğrenen", sonucsuz="Yalnız yön izi", ogren="Yön ve sonuç izi")
    sonuc = {}
    for oran in (10, 50):
        print("Değişim %", oran, "| Su % | Ham enerji/tur | Ölüm | İlk ölüme dek sağ tur | İkinci seçim %")
        for k, ad in adlar.items():
            v = olc(k, oran)
            sonuc[oran,k] = v[0]
            print(f"{ad:18} {v[0]:6.2f} {v[1]:8.3f} {v[2]:7.2f} {v[3]:8.2f} {v[4]:7.2f}")
    # Eşikler bu oyuna aittir. İki ortam aynı kodla ayrı başlangıçlardan koşulur.
    ok = (sonuc[10,"ogren"] >= 80 and
          sonuc[10,"ogren"] >= max(sonuc[10,k] for k in ("izsiz","sonucsuz","sol","rastgele"))+20
          and abs(sonuc[50,"ogren"]-50) <= 3)
    print("001 ölçütü", "GEÇTİ" if ok else "GEÇMEDİ")
    if not ok:
        raise SystemExit(1)


def ana():
    p = argparse.ArgumentParser(description="İki su kaynağı", add_help=False)
    p.add_argument("--kip", choices=["deneme","dogum","devam"], default="deneme")
    p.add_argument("--adim", type=int, default=4096)
    p.add_argument("--drive", action="store_true")
    p.add_argument("--klasor", type=Path, default=Path.cwd())
    a = p.parse_args([] if "ipykernel" in sys.modules and "__file__" not in globals() else None)
    if a.kip == "deneme":
        deneme()
        return
    if a.adim < 1:
        raise ValueError("Adım sayısı pozitif olmalı.")
    if a.drive:
        from google.colab import drive
        drive.mount("/content/drive")
        a.klasor = Path("/content/drive/MyDrive")
        if not os.path.ismount("/content/drive"):
            raise RuntimeError("Drive bağlı değil. Yerel doğum yapılmadı.")
    ilerle(a.klasor/AD, a.kip == "dogum", a.adim)


if __name__ == "__main__":
    ana()
