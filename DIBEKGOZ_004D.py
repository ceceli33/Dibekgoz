"""004D · Hasarın eski ilişkiyle uyumunu öğrenme. NumPy ve 004C gerekir."""
import argparse
from pathlib import Path
import numpy as np
import DIBEKGOZ_004C as c

b, r = c.b, c.r
AD = ("çift", "sabit", "öğrenen", "zayıflat", "birlikte", "sıfır")
IC = np.array([False, True, True, True, True, True])
OGREN = np.array([False, False, True, False, True, False])
AZALT = np.array([False, False, False, True, True, False])


def kur(n):
    u = np.zeros((n, len(AD), 37))
    u[:, :, -1] = -2.4
    return dict(u=u, g=np.ones(u.shape[:2]), w=np.zeros(u.shape[:2]),
                e=np.full(u.shape[:2], 12))


def adim(a, olay, kesif, su, tehlike):
    u, g, w, e = (a[k] for k in ("u", "g", "w", "e"))
    z = r.Z[olay]
    bag = r.lojit(np.einsum("bi,bki->bk", z, u))
    p = bag*g
    koru = (p > 1/6) & ~kesif[:, None]
    hasar = ~koru & tehlike[:, None]
    temiz = ~koru & ~hasar
    # Tek bağlantı, gözlenen hasarı korunma öncesi ilişki puanından kestirir.
    # Önce eski w ile karar verilir. Kapalı geri bildirimde hiçbir iz değişmez.
    x = bag - 1/6
    uyum = r.lojit(w*x)
    w += .12*OGREN*x*(hasar - (~koru)*uyum)
    art = np.where(OGREN, uyum, .8)
    # Ayrı müdahale: düşük geçerlilikte beklenmeyen hasar eski ağırlıkları
    # doğum değerine yaklaştırır. Bu kural tasarımdır, öğrenilmiş değildir.
    oran = .4*AZALT*hasar*(1-g)*(1-bag)**4
    u *= (1-oran[:, :, None])
    u[:, :, -1] -= 2.4*oran
    hata = (hasar - (~koru)*p)*np.where(IC, (1-bag)/np.maximum(1-p, 1e-12), 1.)
    u += np.einsum("bi,bk->bki", z, .045*hata)
    g += IC*(art*hasar*(1-g) - .3*temiz*bag**2*g)
    np.clip(g, .01, 1., out=g)
    e[:] = np.minimum(12, e+np.where(su[:, None], 1, -2)-koru-6*hasar)
    olum = e <= 0
    e[olum] = 12
    return np.stack((olum, hasar, koru & ~tehlike[:, None], koru & tehlike[:, None]), axis=2)


def dene(d, grup, ortak=False):
    bas = 41000+1000*(grup-1)
    ts = range(bas, bas+64)
    ev, teh, kes, su = b.ortam(ts, d)
    kurallar = np.stack([c.kurallar(t, h[1]) for t, h in zip(ts, teh)], axis=1)
    sat = np.arange(64)
    a = kur(64)
    ilk = kur(64)
    toplam = np.zeros((len(AD), 4), int)
    print(AD)
    print("Ölüm, hasar, gereksiz korunma, önlenen, eski işarete gereksiz tepki")
    for i in range(c.N):
        o = ev[:, i]
        zarar = kurallar[0, sat, o] if i < b.BAS else np.zeros(64, bool)
        toplam += adim(a, o, kes[:, i], su[:, i], zarar).sum(0)
        if ortak:
            # Tanı deneyi: bağlantı sabit kolun yaşadıklarını izleyerek öğrenir.
            # Deney müdahaleleri yalnız dönüşte davranışı değiştirebilir.
            for k in ("u", "g", "e"):
                a[k][:, 2:5] = a[k][:, 1:2]
    print("geçmiş", toplam.tolist())
    print("bağlantı", a["w"].mean(0).round(4).tolist())
    for k in a:
        if not np.array_equal(a[k][:, 1], a[k][:, -1]):
            raise AssertionError("Sıfır kontrolünün geçmişi ayrıştı")
        if k != "e":
            a[k][:, -1] = ilk[k][:, -1]
    for ad, yeni in zip(("aynı", "ters", "bağımsız"), kurallar):
        m = {k: v.copy() for k, v in a.items()}
        sonuc = []
        goruldu = np.zeros_like(m["g"], bool)
        tepki = np.zeros_like(m["g"])
        for i in range(c.N, c.N+512):
            o = ev[:, i]
            v = adim(m, o, kes[:, i], su[:, i], yeni[sat, o])
            hasar = v[:, :, 1]
            sec = hasar & ~goruldu
            tepki[sec] = m["g"][sec]
            goruldu |= hasar
            yanlis = v[:, :, 2] & kurallar[0, sat, o, None]
            sonuc.append(np.concatenate((v, yanlis[:, :, None]), axis=2))
        y = np.stack(sonuc)
        print(ad, "ilk_g", tepki.sum(0).tolist(), goruldu.sum(0).tolist())
        for isim, bolum in (("ilk", y[:64]), ("son", y[-64:]), ("tüm", y)):
            print(ad, isim, bolum.sum((0, 1)).tolist())
        olum = y[:, :, :, 0].sum(0)
        for j in (1, 3, 5):
            fark = olum-olum[:, j, None]
            print(ad, AD[j], "ölüm az/eşit/fazla", np.stack([(fark < 0).sum(0),
                  (fark == 0).sum(0), (fark > 0).sum(0)], axis=1).tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="004D · Seçici tepki deneyi")
    p.add_argument("--grup", type=int, choices=range(1, 7), default=1)
    p.add_argument("--kayit", type=Path)
    p.add_argument("--ortak", action="store_true", help="Dönüş öncesi sabit kolun geçmişini paylaş")
    args = p.parse_args()
    if args.kayit:
        d = r.ilk.oku(args.kayit)
    else:
        d = r.ilk.yeni()
        for _ in range(4096):
            r.ilk.adim(d)
    dene(d, args.grup, args.ortak)
