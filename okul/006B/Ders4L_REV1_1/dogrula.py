"""4L REV1.1 • Açık özetin iç tutarlılığını Python 3.8+ ile denetler.

Eşli log farkları log(1 + yaşam) üzerinden hesaplanmıştır. L5'in net
yararında maliyet, beceri farklarında yüzde puan kullanılır. L9'un asıl
karşılaştırması ÖZ eksi BEKLE'dir. Bu denetim yayımlanan özetlerden
çalışır. Ham verileri, güven aralıklarının tümünü veya eğitimi üretmez.
"""
import json
import math
from itertools import product
from pathlib import Path
from statistics import mean, NormalDist


def kontrol(kosul, ad):
    if not kosul:
        raise ValueError(f"Tutarsız özet • {ad}")


def yakin(a, b, ad):
    kontrol(math.isclose(a, b, abs_tol=2e-8, rel_tol=0), f"{ad} ({a} / {b})")


def farklar(nesne):
    if not isinstance(nesne, dict):
        return
    if "aralik" in nesne:
        yield nesne
    else:
        for alt in nesne.values():
            yield from farklar(alt)


def hukumler(r):
    """Tamamlanan bu koşunun destek eşiklerini bildirilen aralıklarla sına."""
    s = r["esikler"]
    h = r["hukumler"]
    v = [None] + [h[f"L{i}"]["sayi"] for i in range(1, 10)]
    for i, n in enumerate((6144, 0, 6144, 1024, 28, 0, 2048, 2712, 7168), 1):
        for x in farklar(v[i]):
            kontrol(x["n"] == n and len(x["akis"]) == 2, f"L{i} örnek sayısı")
            yakin(mean(x["akis"]), x["m"], f"L{i} eşit akış ağırlığı")
            kontrol(x["aralik"][0] <= x["m"] <= x["aralik"][1], f"L{i} aralığı")

    def ustun(x, esik=0):
        return min(x["akis"]) > esik/2 and x["m"] >= esik and x["aralik"][0] > 0

    destek = {}
    dogan, toplam = v[1]["dogan_hucre"]
    kontrol(0 < dogan <= toplam == 12, "kör hücre sayısı")
    destek[1] = ustun(v[1]["devre_yok"], s["ETKI"]) and all(
        ustun(v[1][f"devre_{k}"]) for k in ("ceviri", "cift", "karisik"))
    kontrol(v[2]["deneme"] == 24, "gereksiz devre sınaması")
    destek[2] = v[2]["oneri"] <= s["YANLIS_DOGUM"]
    d, n = v[3]["dogru_tur"]
    kontrol([d, n] == [a+b for a, b in zip(v[3]["herkes"], v[3]["yari"])], "türler")
    destek[3] = d/n >= 0.9 and ustun(v[3]["devre_mandalsiz"])
    destek[4] = all(ustun(v[4][f"lehim_{k}_{u}"],
                          s["ETKI"] if (k, u) == ("silindi", 96) else 0)
                    for k in ("silindi", "karisik") for u in (0, 32, 96))
    destek[5] = (ustun(v[5]["boş defter"]) and ustun(v[5]["etiketi karıştırılmış defter"])
                 and v[5]["tek satırlık kural"]["aralik"][0] > -s["ESDEGER"])
    a, b = v[6]["kendi kendine biten sınav + defter"], v[6]["sabit 512"]
    for x in v[6].values():
        kontrol(x["zarar"] + x["yarar"] + x["belirsiz"] == 36, "L6 adaylar")
    destek[6] = (a["kacan"]/a["zarar"] <= b["kacan"]/b["zarar"] + s["KACAN_FAZLA"]
                 and a["ret"]/a["yarar"] <= s["YANLIS_RET"]
                 and a["gecis"] <= s["SINAV_PAYI"]*b["gecis"])
    print(f'L6 • Sınav geçişlerinde tasarruf %{100*(1-a["gecis"]/b["gecis"]):.4f}')
    beceri = v[7]["beceri"]
    kontrol(len(beceri) == 11, "korunan beceriler")
    destek[7] = (min(v[7]["kanit_baslangic"]["akis"]) > 0 and
                 all(min(x["aralik"][0], *x["akis"]) > -s["BECERI"] for x in beceri.values()))
    destek[8] = (v[8]["yasam"]["aralik"][0] > s["KORUMA"]
                 and v[8]["kazma_puan"]["aralik"][0] > -s["BECERI"])
    destek[9] = ustun(v[9]["BEKLE"], s["ETKI"])
    for i, durum in destek.items():
        kayit = h[f"L{i}"]["hukum"]
        kontrol(kayit in {"DESTEKLENDİ", "YETERSİZ KANIT"}
                and durum == (kayit == "DESTEKLENDİ"), f"L{i} destek eşiği")
    print(f"4L • Dokuz karar tutarlı. Desteklenen {sum(destek.values())}/9.")


def ana(r):
    k = r["kapsam"]
    kontrol((k["soy"], k["akis"], k["is"], k["panel"], k["panel_basina"])
            == (1, 2, 523, 371, 512), "deney kapsamı")
    for bolum in ("kor", "canli"):
        g = r[bolum]
        for kol, tum in g["tumu"].items():
            parca = [g[q][kol] for q in ("duz", "degisen")]
            kontrol(sum(x["n"] for x in parca) == tum["n"], f"{bolum} • {kol}")
            for birim in ("adim", "odul"):
                yakin(sum(x["n"]*x[birim] for x in parca)/tum["n"],
                      tum[birim], f"{bolum} • {kol} • {birim}")
    m = r["gecis"]
    ic = sum(sum(a.values()) for a in m["ic"].values())
    kontrol(ic + m["ogretici"] + m["gelistirme"] + m["olcum"] == m["toplam"], "maliyet")
    e = r["evreler"]
    kontrol(len(e) == 14, "evre sayısı")
    for kol, x in r["canli"]["tumu"].items():
        yakin(mean(a["adim"][kol] for a in e), x["adim"], f"14 evre • {kol}")
        kontrol(x["n"] == 14 * k["panel_basina"], kol)

    # Akış başına yedi eşit panel. Karşılaştırma sırası ÖZ eksi BEKLE.
    y = r["hukumler"]["L9"]["sayi"]["BEKLE"]
    for j, bloklar in enumerate(([24,64,80,112,136,184,224], [24,56,88,104,152,176,224])):
        q = [x for x in e if x["akis"] == j+1]
        kontrol([x["blok"] for x in q] == bloklar, "blok sırası")
        yakin(mean(x["oz_eksi_bekle_log"] for x in q), y["akis"][j], "akış farkı")
    s = r["esikler"]
    z = NormalDist().inv_cdf(1-0.025/s["IDDIA"])
    varyans = sum(r["oz_eksi_bekle_ornek_varyansi"])/(4*7*k["panel_basina"])
    yaricap = z * math.sqrt(varyans + s["SALINIM"]**2/2)
    for isaret, uc in zip((-1, 1), y["aralik"]):
        yakin(y["m"] + isaret*yaricap, uc, "L9 düzeltilmiş aralık")
    print(f'L9 • ÖZ − BEKLE {y["m"]:+.6f}, aralık ±{yaricap:.6f}')


def yonler(p):
    """Dört komut sol, sağ, yukarı, aşağı sırasıyla. Önce B, sonra A."""
    I = (0, 1, 2, 3)
    A, B = (2, 3, 0, 1), (0, 1, 3, 2)
    kip = {"duz": I, "yatay": (1, 0, 2, 3)}

    def sonuc(m, k, yol):
        a, b = sum(m[:2]), sum(m[2:])
        if yol == "acik":
            for i in (3, 2, 1, 0):
                if m[i]:
                    k = (A if i < 2 else B)[k]
            return k
        if (b > 0 if yol == "AB" else b % 2):
            k = B[k]
        if (a > 0 if yol in ("A", "AB") else a % 2):
            k = A[k]
        return k

    for m, k in product(product((0, 1), repeat=4), I):
        kontrol(sonuc(m, k, "acik") == sonuc(m, k, "ozgun"), "tek-çift eşdeğerliği")
    toplam = dict(ozgun=0, A=0, AB=0, AB_iyilesen_durum=0, AB_bozulan_durum=0, olasi_yon=0)
    for x in p["cakisma_sikligi"]:
        m, g, n = list(map(int, x["maske"])), kip[x["kip"]], x["n"]
        puan = {y: sum(g[sonuc(m, k, y)] == A[B[k]] for k in I) for y in ("ozgun", "A", "AB")}
        for yol, dogru in puan.items():
            toplam[yol] += n*dogru
        toplam["AB_iyilesen_durum"] += n*(puan["AB"] > puan["ozgun"])
        toplam["AB_bozulan_durum"] += n*(puan["AB"] < puan["ozgun"])
        toplam["olasi_yon"] += n*4
    kontrol(toplam == p["esleme"], "yön eşlemesi")
    print("Eşleme • Özgün, yalnız A, iki çift", *(toplam[a] for a in ("ozgun", "A", "AB")))


def pilot(p):
    yonler(p)
    kontrol(p["bloklar"] == [192, 224] and 2*p["durum_her_blok"] == 128, "ara kayıtlar")
    kontrol(p["yeni_grup"]*p["grup_basina"] == sum(p["yeni_kip_sayilari"].values()) == 256,
            "yeni yaşamlar")
    for n, seri in [(12, [p["ilk_adim_12"]]), (12, p["devam_12"].values()),
                    (128, p["devam_128"].values()), (256, p["yeni_256"].values())]:
        for x in seri:
            kontrol(x["n"] == n == x["uzadi"]+x["ayni"]+x["kisaldi"], "eş sayısı")
            kontrol(n-x["ayni"] <= x["komutu_degisen"] <= n, "komut değişimi")
            yakin(x["adim_toplam"]/n, x["adim"], "ortalama yaşam")
    yeni = p["yeni_256"]
    taban = yeni["ozgun"]["adim"]
    for ad, x in yeni.items():
        kontrol(len(x["grup_farklari"]) == p["yeni_grup"], "grup sayısı")
        yakin(mean(x["grup_farklari"]), x["fark"], ad)
        yakin(x["adim"] - taban, x["fark"], ad)
        yakin(100*x["fark"]/taban, x["artis_yuzde"], ad)
        yakin(100*x["dogru"]/x["hareket"], x["yon_yuzde"], ad)
    print(f'CPU • 256 eşli yaşamda AB kuralı {yeni["AB"]["fark"]:+.5f} adım')


if __name__ == "__main__":
    veri = json.loads(Path(__file__).with_name("sonuclar.json").read_text(encoding="utf-8"))
    ana(veri)
    hukumler(veri)
    pilot(veri["cpu_pilotu"])
    print("Açık özetin tutarlılık denetimi geçti.")
