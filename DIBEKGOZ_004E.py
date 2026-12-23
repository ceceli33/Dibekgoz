"""004E · A → güvenli → B → A. Depo kökünde Python ve NumPy ile çalışır."""
import argparse
import numpy as np
import DIBEKGOZ_004D as d

r, b, c = d.r, d.b, d.c
DUNYA = ("aynı", "ters", "bağımsız")


def ortam(grup):
    bas = 41000 + 1000*(grup-1)
    birey = r.ilk.yeni()
    for _ in range(4096):
        r.ilk.adim(birey)
    # 004B'nin ek akışını kesmeden ikinci bir 512'lik bölüm üret.
    satir = []
    for t in range(bas, bas+64):
        ev, teh, kes = r.ortam(t)
        rng = np.random.default_rng(1000000+t)
        for _ in range(2):
            ev = np.concatenate((ev, rng.permutation(256), rng.permutation(256)))
            kes = np.concatenate((kes, rng.integers(0, 16, 512) == 0))
        w = r.dunya(birey, t)
        su = np.fromiter((r.su.tur(w)[2] for _ in range(len(ev))), bool)
        satir.append((ev, kes, su, c.kurallar(t, teh[1])))
    ev, kes, su, k = map(np.stack, zip(*satir))
    assert ev.shape == kes.shape == su.shape == (64, c.N+1024)
    return ev, kes, su, k.swapaxes(0, 1)


def tani(a, etiket):
    # Ağırlıklara yazmadan 64 tehlikeli ve 192 güvenli işareti karşılaştır.
    skor = np.einsum("bki,ji->bkj", a["u"], r.Z)
    alarm = r.lojit(skor)*a["g"][:, :, None] > 1/6
    def sec(x, maske):
        return x.swapaxes(1, 2)[maske].reshape(len(x), -1, len(d.AD)).swapaxes(1, 2)
    fark = sec(skor, etiket)[:, :, :, None] - sec(skor, ~etiket)[:, :, None, :]
    auc = (fark > 0).mean((2, 3)) + .5*(fark == 0).mean((2, 3))
    return np.stack((auc, sec(alarm, etiket).mean(2), sec(alarm, ~etiket).mean(2)), -1)


def kopya(a):
    return {k: v.copy() for k, v in a.items()}


def dene(akim):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    def tur(a, i, k):
        o = ev[:, i]
        tehlike = k[sat, o] if k is not None else np.zeros(n, bool)
        return d.adim(a, o, kes[:, i], su[:, i], tehlike)

    def bolum(a, i, k):
        y = np.stack([tur(a, j, k) for j in range(i, i+512)])
        # İlk olayın kararı o olayın sonucuyla öğrenmeden önce verilir.
        assert np.all(y[:, :, :, [1, 3]].sum((0, 3)) == 128)
        return np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)

    a = d.kur(n)
    for i in range(c.N):
        tur(a, i, kur[0] if i < b.BAS else None)
    ilk = d.kur(n)
    for key in ("u", "g", "w"):
        a[key][:, -1] = ilk[key][:, -1]
    sonuc = {"önce": tani(a, kur[0])}
    for ad, k in zip(DUNYA, kur):
        m = kopya(a)
        sonuc[ad+"/B"] = bolum(m, c.N, k)
        sonuc[ad+"/sonra"] = tani(m, kur[0])
        sonuc[ad+"/B_tanı"] = tani(m, k)
        # Yalnız değerlendirme kopyalarında müdahale. Ana kol kesintisiz sürer.
        for yol, kaynak in (("sıfır", ilk), ("geri", a), ("A", m)):
            x = m if kaynak is m else kopya(kaynak)
            x["e"][:] = m["e"]
            sonuc[ad+"/"+yol] = bolum(x, c.N+512, kur[0])
    return sonuc


def rapor(s):
    print("Kollar", d.AD)
    print("Tanı: AUC, doğru alarm oranı, yanlış alarm oranı")
    print("Oyun: ölüm, hasar, gereksiz korunma, önlenen hasar")
    for ad, x in s.items():
        if x.ndim == 3:
            print(ad, x.mean(0).round(5).tolist())
        else:
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(ad, pencere, x[:, :, i].sum(0).tolist())
    for ad in DUNYA:
        def olum(yol):
            return s[ad+"/"+yol][:, :, -1, 0]
        print(ad, "B+A ölüm", (olum("B")+olum("A")).sum(0).tolist())
        for yol in ("sıfır", "geri"):
            f = olum("A")-olum(yol)
            print(ad, yol, "A ölümü az/eşit/fazla",
                  np.stack([(f < 0).sum(0), (f == 0).sum(0), (f > 0).sum(0)], 1).tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", type=int, nargs="+", choices=range(1, 10), default=[7])
    args = p.parse_args()
    if len(set(args.grup)) != len(args.grup) or len({(g-1)//3 for g in args.grup}) > 1:
        p.error("Aynı panelden farklı gruplar seçin.")
    sonuc = [dene(ortam(g)) for g in args.grup]
    print("Gruplar", args.grup)
    rapor({k: np.concatenate([s[k] for s in sonuc]) for k in sonuc[0]})
