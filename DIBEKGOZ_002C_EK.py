"""002C ek deney. 001'in kendi sonucu ile dış bildirim arasındaki ilişki.
Bu kollar 002C'deki seçiciden daha fazla bilgi kullanır. Kişisel kayıt yazılmaz.
"""
import argparse
import tempfile
from pathlib import Path
import json
import DIBEKGOZ_001 as temel
import DIBEKGOZ_002 as iki
import DIBEKGOZ_002C as ana


def tur(x):
    d, k = x["durum"], x["kapi"]
    # Tercih, bu turun sonucundan ve mesajlarından önce kilitlenir.
    kanal = k["son"]
    if kanal is None:
        kanal = temel.cek(k,"akim",2)
    yon,su,_ = temel.adim(d)
    if x["tur"] == x["degisim"]:
        x["kaynak"] ^= 1
    sahte = temel.cek(x["gurultu"],"akim",2)
    temel.cek(x["gurultu"],"akim",2)
    mesaj = (su,sahte) if x["kaynak"]==0 else (sahte,su)
    if k["kol"] != "ic":
        # Seçilen mesaj saklandıktan sonra yalnız gelecek tercih düzeltilebilir.
        d["birey"]["iz"] = 1 + 2*yon + mesaj[kanal]
    if k["kol"] == "tutarlilik":
        k["son"] = kanal if mesaj[kanal] == su else 1-kanal
    elif k["kol"] == "gec":
        # Önceki iç gözlemin zamanı yanlış eşlenirse ne olur?
        k["son"] = kanal if mesaj[kanal] == k.get("eski",su) else 1-kanal
        k["eski"] = su
    else:
        k["son"] = kanal
    x["tur"] += 1
    return kanal == x["kaynak"],su


def dene(d):
    for kol in ("ic","tutarlilik","gec"):
        x = ana.kur(d,975,kol,1024,10)
        for _ in range(1024):
            tur(x)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"durum.json"
            p.write_bytes(temel.kodla(x))
            y = json.loads(p.read_bytes())
        for _ in range(1024):
            if tur(x)!=tur(y) or x!=y:
                raise AssertionError("Devam ayrıştı")
    print("Ek deneyde geçici devam eşit.")
    for tip,bas in (("sabit",1500),("degisim",1600),("farkli",1700),("bagimsiz",1800)):
        print(tip,"| kanal/su % (16,64,256,1024) | ölüm toplam | 001 dönüş %")
        for kol in ("yuk","ic","tutarlilik","gec"):
            fn = ana.tur if kol=="yuk" else tur
            veri = [ana.kos(d,t,kol,tip,fn) for t in range(bas,bas+ana.N)]
            v = [[sum(a[i][j] for a,_ in veri)/ana.N for j in range(3)] for i in range(4)]
            geri = iki.geri_donus([(None,)*4+(b,) for _,b in veri]) if tip=="degisim" else None
            print(f"{kol:12}", " ".join(f"{a*100:5.1f}/{b*100:4.1f}" if kol!="ic" else f"    —/{b*100:4.1f}" for a,b,_ in v),
                  sum(a[-1][2] for a,_ in veri),"—" if geri is None else f"{geri:.2f}")


if __name__=="__main__":
    p = argparse.ArgumentParser(description="002C ek deneyi")
    p.add_argument("--kayit",type=Path,help="Yalnız okunan 001 dosyası")
    dene(iki.baslangic(p.parse_args().kayit))
