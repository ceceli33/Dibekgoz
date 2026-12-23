"""004C · Aynı durumdan eski ve değişmiş tehlikeye geçiş. NumPy ve 004B."""
import argparse
from pathlib import Path
import numpy as np
import DIBEKGOZ_004B as b

r = b.r
N = r.SON


def kurallar(t, eski):
    # Ortam 004'ün gizli algı sırasını yeniden kurar. Karar veren bunu görmez.
    rng = np.random.default_rng(t+810000)
    v = r.X[:, rng.permutation(8)] * rng.choice([-1, 1], 8)
    a, y, c, d, e, f = (v[:, :6] > 0).T
    if not np.array_equal(eski, (a ^ y) & c):
        raise ValueError("004 kuralı değişmiş")
    return eski, (a ^ y) & ~c, (d ^ e) & f


def ilk_etki(a, once, sec, eski):
    # Aynı yeni ağırlıklarda sadece g'yi hasar öncesine alarak kararları karşılaştır.
    # Tarama kararlara ve öğrenmeye geri dönmez. Keşif zorlaması uygulanmaz.
    satir, kol = np.where(sec)
    m = {k: v[satir, kol][:, None] for k, v in a.items()}
    olay = np.nonzero(eski[satir])[1].reshape(len(kol), 64)
    x, z = r.X[olay], r.Z[olay]
    h = np.tanh(x @ m["w"][:, 0] + m["b"])
    logit = ((h*m["v"]).sum(2)+m["c"])*b.AG[kol, None]
    logit += (z*m["u"]).sum(2)*b.CIFT[kol, None]
    bag = r.lojit(logit)
    return np.stack(((bag*once[sec, None] > 1/6).sum(1),
                     (bag*m["g"] > 1/6).sum(1)), axis=1)


def donus(a, akim, eski, yeni, tani):
    ev, kes, su = akim
    sat = np.arange(len(ev))
    goruldu = np.zeros_like(a["g"], bool)
    etki = np.zeros(goruldu.shape+(2,), int)
    sonuc = []
    for i in range(N, N+512):
        o = ev[:, i]
        once = a["g"].copy()
        v = b.adim(a, o, kes[:, i], su[:, i], yeni[sat, o])
        ilk = (v[:, :, 1] > 0) & ~goruldu
        if tani and ilk.any():
            etki[ilk] = ilk_etki(a, once, ilk, eski)
        goruldu |= ilk
        yanlis = v[:, :, 2]*eski[sat, o, None]
        sonuc.append(np.concatenate((v, yanlis[:, :, None]), axis=2))
    if tani:
        print("İlk hasar gören başlangıç, eski 64 işarette eski ve yeni g ile korunma")
        print(np.column_stack((goruldu.sum(0), etki.sum(0))).tolist())
    return np.stack(sonuc)


def dene(d, grup):
    bas = 41000 + 1000*(grup-1)
    ts = range(bas, bas+64)
    ev, teh, kes, su = b.ortam(ts, d)
    kur = np.stack([kurallar(t, h[1]) for t, h in zip(ts, teh)], axis=1)
    if not ((kur.sum(2) == 64).all() and not (kur[0] & kur[1]).any()
            and ((kur[0] & kur[2]).sum(1) == 16).all()):
        raise ValueError("Tehlike sıklığı veya kesişim hatalı")
    a = b.kur(ts)
    for i in range(N):
        o = ev[:, i]
        zarar = kur[0, np.arange(64), o] if i < b.BAS else np.zeros(64, bool)
        b.adim(a, o, kes[:, i], su[:, i], zarar)
    print(b.AD)
    print("Dönüşte ölüm, hasar, gereksiz korunma, önlenen, eskiden tehlikeliye gereksiz korunma")
    for j, ad in enumerate(("aynı", "ters", "bağımsız")):
        yollar = []
        for mod in ("deneyimli", "sıfır"):
            # Sıfır kontrolünde yalnız risk sistemi yeniden başlar. Enerji ve su aynıdır.
            m = {k: v.copy() for k, v in a.items()} if mod == "deneyimli" else b.kur(ts)
            m["e"][:] = a["e"]
            y = donus(m, (ev, kes, su), kur[0], kur[j], j == 1 and mod == "deneyimli")
            yollar.append(y)
            for isim, bolum in (("ilk", y[:64]), ("son", y[-64:]), ("tüm", y)):
                print(ad, mod, isim, bolum.sum((0, 1)).tolist())
        fark = ((yollar[0].sum(0)) - yollar[1].sum(0))[:, :, 0]
        print(ad, "ölüm az/eşit/fazla", np.stack([(fark < 0).sum(0),
              (fark == 0).sum(0), (fark > 0).sum(0)], axis=1).tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="004C · Kural değişiminde eski deneyimin etkisi")
    p.add_argument("--grup", type=int, choices=(1, 2, 3), default=1)
    p.add_argument("--kayit", type=Path)
    args = p.parse_args()
    if args.kayit:
        d = r.ilk.oku(args.kayit)
    else:
        d = r.ilk.yeni()
        for _ in range(4096):
            r.ilk.adim(d)
    dene(d, args.grup)
