"""004S · Erken yaklaşma izni ve hayatta kalma. CPU, NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004R as r

k, n, N = r.k, r.o.n, r.N
KOL = ("kapalı", "açık", "004N", "004R")
KOSUL = (0, 2, 6, 8)


def ortamlar(grup):
    (z, _, kotu, _, merak), fs, ss = n.gida(grup)
    rng = np.random.default_rng(7700000+grup)
    iyi = rng.integers(2, size=64)
    assert np.array_equal(rng.integers(2, size=z.shape), z)
    u, v, c = rng.random((3,)+z.shape)
    assert np.array_equal(kotu, z != iyi) and np.array_equal(c < 1/16, merak)
    dunya = {}
    for j in KOSUL+(4,):
        sik, tehlike = n.KOSUL[j]
        a, b = n.RISK[tehlike]
        f, sal = u < n.SIK[sik], v < np.where(kotu, b, a)
        assert np.array_equal(fs[..., j], f[N:]) and np.array_equal(ss[..., j], sal[N:])
        dunya[j] = f, sal
    return z, merak, dunya


def test(delta, z, merak, f, sal, egitim):
    agirlik, risk, bas, son, _ = egitim
    w = [a[:, 2] for a in agirlik]  # 004R yemek-tümü
    oran, ara = bas.copy(), son.copy()
    b = len(risk)
    stok = np.full((b, 4), 24)
    enerji = np.full_like(stok, 12)
    sonuc, kayit = [], []
    for t in range(N, 2*N):
        tehlike = np.broadcast_to(risk[np.arange(b), z[t], None], stok.shape)
        baz, erken = r.kararlar(stok, enerji, tehlike)
        x = np.column_stack((r.l.girdi(stok[:, 3], enerji[:, 3], tehlike[:, 3]),
                             2*oran-1, r.zaman(ara)))
        p = r.p.olasilik(w, x[:, None])[:, 0]
        assert np.isfinite(p).all()
        izin = np.column_stack((np.zeros(b, bool), np.ones(b, bool), oran < .5,
                                p > r.p.SECILEN))
        uygun = erken & f[t, :, None] & ~merak[t, :, None]
        git = (baz | (erken & izin) | merak[t, :, None]) & f[t, :, None]
        assert np.array_equal(git & uygun, izin & uygun)
        # Her uygun anda ağın çıktısı. Diğer adımlar -1.
        kayit.append(np.where(uygun[:, 3], p, -1.))
        stok, enerji, y = r.l.beden(stok, enerji, git, sal[t], delta[:, t])
        sonuc.append(np.concatenate((y, uygun[..., None], (izin & uygun)[..., None]), -1))
        ara = np.where(f[t], 0, ara+1)
        oran += (f[t]-oran)/32
    y, log = np.stack(sonuc), np.stack(kayit, 1)
    v = y.sum(0)
    assert (v[..., 0] == v[..., 1]+v[..., 2]).all()
    assert np.array_equal((log > r.p.SECILEN).sum(1), v[:, 3, 7])
    ayni = v[:, 3, 6] == v[:, 3, 7]
    assert np.array_equal(y[:, ayni, 1], y[:, ayni, 3])
    ilk = np.where(y[..., 0].any(0), y[..., 0].argmax(0)+1, N)
    return np.concatenate((v, ilk[..., None]), -1), log


def dene(akim, arka, grup):
    z, merak, dunya = ortamlar(grup)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]

        def egit(j):
            f, sal = dunya[j]
            return r.gecmis(delta, z, f[:N], sal, merak, grup)

        ortak = egit(4)
        for j in KOSUL:
            for tip, egitim in (("yerel", egit(j)), ("ortak", ortak)):
                key = f"{tip}/{ad}/{j}/"
                once = [a.copy() for a in egitim[0]+list(egitim[1:])]
                s[key+"v"], s[key+"log"] = test(delta, z, merak, *dunya[j], egitim)
                assert all(np.array_equal(x, y) for x, y in zip(once, egitim[0]+list(egitim[1:])))
    return s


def rapor(veriler):
    print(KOL, "ölüm, enerji, açlık, yaklaşma, yemek, darbe, uygun, izin, ilk ölüm adımı toplamı")
    for tip in ("yerel", "ortak"):
        def al(son):
            return np.array([[np.concatenate([v[f"{tip}/{ad}/{j}/{son}"] for v in veriler])
                              for ad in k.DUNYA] for j in KOSUL])
        v, log = al("v"), al("log")
        print(tip)
        for i, j in enumerate(KOSUL):
            say = v[i].sum((0, 1))
            p = log[i][log[i] >= 0]
            print(n.KOSUL[j], "ölüm", say[:, 0], "ilk ölüm adımı ort.",
                  v[i, ..., 8].mean((0, 1)).round(2))
            print("ağ", say[3], "ret", say[3, 6]-say[3, 7],
                  "tahmin min/medyan/maks", np.percentile(p, [0, 50, 100]) if len(p) else "-")
            # Sabit kayıtta eşik taraması. Farklı eylemlerle beden yeniden yürütülmez.
            if len(p):
                print("0,50 / 0,75 / 0,90 üzerinde kalan pay",
                      (p[:, None] > [.50, .75, .90]).mean(0).round(4))
        toplam = v.sum((0, 1))
        print("toplam", toplam.sum(0))
        idx = np.random.default_rng(40060).integers(len(toplam), size=(10000, len(toplam)))
        for j in (0, 1, 2):
            fark = toplam[:, 3, 0]-toplam[:, j, 0]
            print("ağ eksi", KOL[j], fark.sum(), np.percentile(fark[idx].sum(1), [2.5, 97.5]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(58, 59, 60), default=[58, 59, 60])
    parser.add_argument("--kaydet", action="store_true", help="Adım kayıtlarını NPZ olarak sakla")
    args = parser.parse_args()
    if len(set(args.grup)) != len(args.grup):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in args.grup:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        s = dene(akim, arka, grup)
        if args.kaydet:
            np.savez_compressed(f"004S_{grup}.npz", **s)
        veriler.append(s)
    rapor(veriler)
