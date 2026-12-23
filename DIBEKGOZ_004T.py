"""004T · Dört karar eşiğiyle bağımsız bedenlerin hayatta kalması."""
import argparse
import numpy as np
from DIBEKGOZ_004S import k, n, N, KOSUL, ortamlar, r

ESIK = (r.p.SECILEN, .50, .75, .90)
KOL = ("kapalı", "açık", "004N")+ESIK
assert ESIK[0] == .10


def test(delta, z, merak, f, sal, egitim):
    agirlik, risk, bas, son, _ = egitim
    w = [a[:, 2] for a in agirlik]  # 004R yemek-tümü
    oran, ara = bas.copy(), son.copy()
    b = len(risk)
    stok = np.full((b, len(KOL)), 24)
    enerji = np.full_like(stok, 12)
    sonuc, kayit = [], []
    for t in range(N, 2*N):
        tehlike = np.broadcast_to(risk[np.arange(b), z[t], None], stok.shape)
        baz, erken = r.kararlar(stok, enerji, tehlike)
        # Sıklık ve zaman dış olaylardan, stok ve enerji kendi kararlarından gelir.
        x = np.concatenate((r.l.girdi(stok[:, 3:], enerji[:, 3:], tehlike[:, 3:]),
                            np.broadcast_to(np.stack((2*oran-1, r.zaman(ara)), -1)[:, None],
                                            (b, len(ESIK), 2))), -1)
        p = r.p.olasilik(w, x)
        assert np.isfinite(p).all()
        izin = np.column_stack((np.zeros(b, bool), np.ones(b, bool), oran < .5, p > ESIK))
        uygun = erken & f[t, :, None] & ~merak[t, :, None]
        git = (baz | (erken & izin) | merak[t, :, None]) & f[t, :, None]
        assert np.array_equal(git & uygun, izin & uygun)
        # Her uygun anda ağın çıktısı. Diğer adımlar -1.
        kayit.append(np.where(uygun[:, 3:], p, -1.))
        stok, enerji, y = r.l.beden(stok, enerji, git, sal[t], delta[:, t])
        sonuc.append(np.concatenate((y, uygun[..., None], (izin & uygun)[..., None]), -1))
        ara = np.where(f[t], 0, ara+1)
        oran += (f[t]-oran)/32
    y, log = np.stack(sonuc), np.stack(kayit, 1)
    v = y.sum(0)
    assert (v[..., 0] == v[..., 1]+v[..., 2]).all()
    assert np.array_equal((log > ESIK).sum(1), v[:, 3:, 7])
    for i in range(3, len(KOL)):
        for j, say in ((0, 0), (1, v[:, i, 6])):
            ayni = v[:, i, 7] == say
            assert np.array_equal(y[:, ayni, j], y[:, ayni, i])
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
        v = np.array([[np.concatenate([s[f"{tip}/{ad}/{j}/v"] for s in veriler])
                       for ad in k.DUNYA] for j in KOSUL])
        print(tip)
        for j, a in zip(KOSUL, v):
            say = a.sum((0, 1))
            print(n.KOSUL[j], "ölüm", say[:, 0], "izin yüzdesi",
                  (100*say[:, 7]/np.maximum(1, say[:, 6])).round(2))
        toplam = v.sum((0, 1))
        print("toplam", toplam.sum(0))
        idx = np.random.default_rng(40063).integers(len(toplam), size=(10000, len(toplam)))
        for i in range(3, len(KOL)):
            for j in (2, 3):
                if i == j:
                    continue
                fark = toplam[:, i, 0]-toplam[:, j, 0]
                print(KOL[i], "eksi", KOL[j], fark.sum(),
                      np.percentile(fark[idx].sum(1), [2.5, 97.5]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(61, 62, 63), default=[61, 62, 63])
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
            np.savez_compressed(f"004T_{grup}.npz", **s)
        veriler.append(s)
    rapor(veriler)
