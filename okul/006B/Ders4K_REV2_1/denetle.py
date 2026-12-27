"""4K REV2.1 toplu sonuç denetimi. Python 3.9+ standart kitaplığı."""
import csv
import hashlib
import math
from pathlib import Path
from statistics import NormalDist, mean

KOK = Path(__file__).resolve().parent
KRITIK = NormalDist().inv_cdf(1 - .025 / 8)


def denetle(kosul, neden):
    if not kosul:
        raise ValueError(neden)


def oku(ad, n):
    with (KOK / (ad + ".csv")).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    denetle(len(rows) == n and all(None not in r and None not in r.values() for r in rows), ad)
    return rows


def birlikte(satirlar, deger="log_fark", hata="log_sh"):
    denetle(sorted(q["akis"] for q in satirlar) == ["1", "2"], "Akış çifti eksik")
    x = [float(q[deger]) for q in satirlar]
    e = KRITIK * math.hypot(*(float(q[hata]) for q in satirlar)) / 2
    m = mean(x)
    return m, m - e, m + e, min(x) > 0 and m >= .10 and m - e > 0


def esit(a, b):
    denetle(math.isclose(a, b, abs_tol=1e-7, rel_tol=0), (a, b))


def main():
    for satir in (KOK / "SHA256SUMS.txt").read_text("utf-8").splitlines():
        oz, ad = satir.split("  ")
        denetle(Path(ad).name == ad, ad)
        denetle(hashlib.sha256((KOK / ad).read_bytes()).hexdigest() == oz, ad)

    d = oku("donus", 16)
    o = oku("ozyonetim", 4)
    k = oku("esli_farklar", 18)
    y = oku("yapi", 40)
    f = oku("catallar", 24)
    maliyet = oku("maliyet", 28)
    denetle(len({(q["akis"], q["kol"]) for q in d}) == 16, "DÖNÜŞ")
    denetle(len({(q["akis"], q["senaryo"]) for q in o}) == 4, "ÖZ")
    denetle(len({(q["akis"], q["benlik"], q["ortam"]) for q in f}) == 24, "Çatallar")
    for q in d + o:
        if q["ic_gecis"]:
            esit(int(q["ic_gecis"]), sum(int(q[t + "_gecis"]) for t in ("ogrenme", "nobet", "sinav")))
            esit(int(q["ogrenme_gecis"]), 8192 * int(q["ogrenme_blok"]))
    farklar = [x for x in o if x["senaryo"] == "DÖNÜŞ"]
    denetle(len(farklar) == 2, "H1")
    for q in farklar:
        u = int(q["uyanma_u"])
        denetle(int(q["ilk_evre_son"]) < u and int(q["uyanma_sayisi"]) == 1, "H1")
        denetle(int(q["ilk_guncelleme_u"]) == u + 1 and q["ilk_agirlik_degisti"] == "1"
                and (q["ilk_sayac_farki"], q["ilk_adam_farki"]) == ("1", "8")
                and 0 < float(q["ilk_norm"]) < math.inf, "H2")
        adet = [int(r["ogrenme_blok"]) for r in d if r["akis"] == q["akis"] and r["kol"] in ("ÖZ", "TAKVİM")]
        denetle(adet == [int(q["ogrenme_blok"])] * 2, "Eş güncelleme")
    for q in d:
        ref = next(t for t in d if t["akis"] == q["akis"] and t["kol"] == q["referans"])
        esit(float(q["yasam"]) - float(ref["yasam"]), float(q["yasam_farki"]))
    for h, kol, beklenen in (("H3", "ÖZ", True), ("H4", "araÖZ", False)):
        par = [q for q in d if q["kol"] == kol]
        m, alt, ust, destek = birlikte(par)
        denetle(destek == beklenen and sum(int(q["n"]) for q in par) == 2048, h)
        print(f"{h}  yaşam farkı {mean(float(q['yasam_farki']) for q in par):+.2f}  log {m:+.5f} [{alt:+.5f}, {ust:+.5f}]")
    kit = [q for q in o if q["senaryo"] == "KITLIK"]
    _, alt, _, _ = birlikte([q for q in k if q["senaryo"] == "KITLIK" and q["rakip"] == "BEKLE"], "oz_eksi_rakip_log")
    denetle(alt > -.05 and max(int(q["ogrenme_blok"]) for q in kit) <= 64, "H5")

    # Net yarar, öğrenme seçildiyse saklı log farkı eksi 0,02. Aralıklar deneyden alınır.
    gecen = []
    for r in oku("kural", 3):
        for a in ("1", "2"):
            g = [q for q in f if q["akis"] == a]
            p = mean(int(q["defter_ogren"]) for q in g)
            def fark(q):
                secim = {"boş defter": int(q["bos_ogren"]), "eş sayıda rastgele": p,
                         "yalnız anlık ihtiyaç": int(q["anlik_ogren"])}[r["rakip"]]
                return (int(q["defter_ogren"]) - secim) * (float(q["log_fark"]) - .02)
            esit(float(r["akis_" + a]), mean(map(fark, g)))
        esit(float(r["ortalama"]), (float(r["akis_1"]) + float(r["akis_2"])) / 2)
        if min(float(r[s]) for s in ("akis_1", "akis_2", "alt")) > 0:
            gecen.append(r["rakip"])
    denetle(set(gecen) == {"boş defter", "eş sayıda rastgele"}, "H6")
    for q in f:
        m, e = float(q["log_fark"]), 1.96 * float(q["log_sh"])
        sinif = "zarar" if m < -.05 and m + e < 0 else "yarar" if m > .03 and m - e > 0 else "diğer"
        denetle(q["sinif"] == sinif, q["ortam"])
        kisa = float(q["kisa_log"]) > 0
        denetle(int(q["yalniz_kisa_benimse"]) == kisa and
                int(q["birlikte_benimse"]) == (kisa and float(q["defter_son"]) > 0) and
                int(q["eski_benimse"]) == (float(q["eski_z"]) > -3), "Sınav")
    zarar = [q for q in f if q["sinif"] == "zarar"]
    yarar = [q for q in f if q["sinif"] == "yarar"]
    denetle((len(zarar), len(yarar)) == (5, 3) and all(q["ortam"] == "hissiz" for q in zarar), "H7 payda")
    denetle(sum(int(q["eski_benimse"]) for q in zarar) == 3, "Eski sınav")
    for t in ("yalniz_kisa_benimse", "birlikte_benimse"):
        denetle(all(q[t] == "0" for q in zarar) and all(q[t] == "1" for q in yarar), t)
    denetle(sum(q["yalniz_kisa_benimse"] == q["birlikte_benimse"] for q in f) == 22, "Ek inceleme")
    g = [int(q["sinav_gecis"]) for q in o]
    denetle(min(g) >= 0 and max(g) <= 3116845 / 4 and sum(g) == 1349015, "H7 maliyet")
    denetle(sum(int(q["gecis"]) for q in maliyet) == 114179508, "Toplam maliyet")
    for q in y:
        esit(mean(float(q["yasam_" + a]) for a in "abcd"), float(q["yasam_abcd"]))
        esit(mean(float(q["yasam_" + a]) for a in "ab"), float(q["yasam_ab"]))
    panel = [q for q in y if (q["grup"], q["kol"], q["evre"]) == ("YER", "GERÇEK", "sil")]
    for alan in ("fark_yok", "fark_karisik", "kaynakli"):
        m, alt, ust, destek = birlikte(panel, "log_" + alan, "se_" + alan)
        denetle(not destek and alt < 0 < ust, "H8")
        print(f"H8  {alan} {m:+.5f} [{alt:+.5f}, {ust:+.5f}]")
    denetle(all(q["ihtiyac"] == "enerji" and float(q["dogrulama_z"]) >= float(q["deneme_esigi_z"])
                for q in oku("zaman_kodu", 2)), "Zaman kodu")
    oku("yeniden_oynatma", 12)
    print("Toplu sonuçlar tutarlı. Desteklenenler H1, H2, H3, H5, H7. Yetersiz kanıt H4, H6, H8.")


if __name__ == "__main__":
    main()
