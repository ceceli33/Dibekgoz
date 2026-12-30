"""AVUL 0.006 REV1 sayım denetimi. Yalnız Python standart kitaplığını kullanır.

AUROC ve %95 güven aralıkları doğrudan kayıttan okunur. Ham riskleri,
eski karar dizilerinin özdeşliğini ve yeniden örneklemeyi sınamaz.
"""
import json
import math
from pathlib import Path

KOK = Path(__file__).resolve().parent
ESKI = (90, 90, 90, 90, 80, 80, 85, 80, 85, 80)
YENI = (90, 85, 80, 80, 80, 80, 85, 80, 80, 75)
GRUP = "VUTNEFK"
N = 2560


def oku(yol):
    return json.loads((KOK / yol).read_text(encoding="utf-8"))


def denetle(kosul, konu):
    if not kosul:
        raise ValueError(f"Kayıt tutarsızlığı — {konu}")


def esit(a, b, konu):
    denetle(math.isclose(a, b, rel_tol=0, abs_tol=1e-8), konu)


def gecti(eski, yeni):
    # Bir öğrenci veya 12 kişilik grup. Yuvarlamadan, soru sayılarıyla karşılaştır.
    for satirlar, baraj in ((eski, ESKI), (yeni, YENI)):
        toplam = [sum(s) for s in zip(*satirlar)]
        n = 256 * len(satirlar)
        if any(100 * x < b * n for x, b in zip(toplam, baraj)):
            return False
        if 100 * sum(toplam[:10]) < 85 * n * 10:
            return False
    # Alan 19 için payda başlangıç hatalarıdır. Grupta önce sayılar toplanır.
    hata, onarim = toplam[10:]
    return hata > 0 and 100 * onarim >= 80 * hata


def satir(r):
    k = r["id"]
    x = r["fields"]
    denetle(len(x) == 12 and all(type(v) is int and 0 <= v <= 256 for v in x), k)
    denetle(max(0, x[8] + x[10] - 256) <= x[11] <= min(x[8], x[10]), k)
    denetle(sum(x[:10]) == r["main"] and x[6] + x[7] + x[9] == r["cue"], k)
    a, b, e = r["awake"], r["first"], r["early"]
    denetle(0 < a < N and 0 <= e <= a and 0 <= N - b - e <= N - a, k)
    denetle(0 <= r["fix"] <= e and 0 <= r["harm"] <= a - e, k)
    denetle(r["main"] == b + r["fix"] - r["harm"], k)
    beklenen = b + a * (r["heavy"] - b) / N
    esit(beklenen, r["expected"], k)
    r["expected"] = beklenen
    return x


def say(kayitlar, ozet):
    alanlar = "ok first main pair heavy awake expected early fix harm blind cue first19"
    s = {ad: math.fsum(r[ad] for r in kayitlar) for ad in alanlar.split()}
    n = N * len(kayitlar)
    a = s["awake"]
    s.update(n=n, opened=a/n, accuracy=s["main"]/n, at_risk=s["early"]/a,
             at_rest=(n - s["first"] - s["early"]) / (n - a))
    for ad, deger in s.items():
        esit(deger, ozet[ad], ad)
    return s


def main():
    ozet = oku("kayit/summary.json")
    puan = oku("kayit/scores.json")
    ortak = oku("../0.005/kayit/ortak.json")
    tablo = {(r["pool"], r["id"]): r for r in puan}
    beklenen = {(t, f"{g}{i:02}") for t in range(2) for g in GRUP for i in range(12)}
    denetle(len(puan) == 168 and set(tablo) == beklenen, "havuz ve öğrenci listesi")
    kalan, gruplar, havuz = [], [], []
    for t, ad in enumerate("AB"):
        eski = ortak[ad]["rows"]
        denetle(len(eski) == 12 and all(len(x) == 10 for x in eski)
                and all(type(v) is int and 0 <= v <= 256 for x in eski for v in x), ad)
        for g in GRUP:
            yeni = []
            for i in range(12):
                k = f"{g}{i:02}"
                r = tablo[t, k]
                x = satir(r)
                yeni.append(x)
                sonuc = gecti([eski[i]], [x])
                denetle(sonuc is r["ok"], ad + k)
                if not sonuc:
                    kalan.append([t, k, x])
            if not gecti(eski, yeni):
                gruplar.append([t, g])
        havuz.append(say([r for r in puan if r["pool"] == t], ozet[ad]))
    z = say(puan, ozet["all"])
    adet = 84 - len({k for _, k, _ in kalan})
    denetle(kalan == ozet["failed"] and gruplar == ozet["groups"]
            and adet == ozet["n_unique_passed"], "bireysel ve grup sonuçları")

    fark = {}
    for ad in ("first", "expected", "heavy", "pair"):
        fark[ad] = 100 * (z["main"] - z[ad]) / z["n"]
        esit(fark[ad], ozet["difference"][ad]["pp"], ad)
    # Her satırda her iki yolun kullanıldığı satir() içinde denetlendi.
    aralik = ozet["difference"]
    hedef = [
        ozet["auc"] >= 0.70,
        z["at_risk"] >= 2 * z["at_rest"] and all(h["at_risk"] > h["at_rest"] for h in havuz),
        0.05 <= z["opened"] <= 0.60,
        all(h["fix"] > h["harm"] for h in havuz) and aralik["first"]["interval"][0] > 0,
        aralik["expected"]["interval"][0] > 0 and fark["heavy"] >= -1 and z["opened"] <= 0.60,
    ]
    sonuc = not kalan and not gruplar and all(hedef)
    denetle(hedef == ozet["conditions"] and sonuc is ozet["passed"], "beş hedef ve karar")
    print(f"20 alan, iki ortalama ve onarım • {adet}/84 öğrenci, {14-len(gruplar)}/14 grup")
    print(f"Alan 11–20 • {z['main']:.0f}/{z['n']} doğru • açılma %{100*z['opened']:.3f}")
    print("AUROC ve %95 güven aralıkları kayıttan okundu. Ham veriden yeniden hesaplanmadı.")
    adlar = ("Hata sıralaması", "Risk ayrımı", "Kapı kullanımı", "Net düzeltme", "Karşılaştırmalar")
    for i, (ad, durum) in enumerate(zip(adlar, hedef), 1):
        print(f"{i}. {ad} • {'geçti' if durum else 'kaldı'}")
    if not sonuc:
        raise SystemExit("Genel sonuç geçmedi.")


if __name__ == "__main__":
    main()
