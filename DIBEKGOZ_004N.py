"""004N · Besin sıklığı, saldırı riski ve iki karar düzeltmesi. CPU, NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004M as m

k, N = m.k, m.N
SIK = {"kıt": 1/6, "normal": 1/3, "bol": 2/3}
RISK = {"düşük": (.05, .35), "orta": (.15, .75), "yüksek": (.40, .90)}
AD = ("004K", "erken", "vazgeç", "ikisi", "uzman", "güncel erken",
      "güncel ikisi", "güncel uzman", "sıklık+kural", "sıklık+uzman")
KOSUL = tuple((a, b) for a in SIK for b in RISK)


def gida(grup):
    # Ortak rastgele sayılar. Kıt fırsatlar normalin, normal de bolun alt kümesi.
    rng = np.random.default_rng(7700000+grup)
    iyi = rng.integers(2, size=64)
    z = rng.integers(2, size=(2*N, 64))
    u, v, c = rng.random((3, 2*N, 64))
    kotu = z != iyi
    firsat = np.stack([u < SIK[a] for a, b in KOSUL], axis=-1)
    saldiri = np.stack([v < np.where(kotu, RISK[b][1], RISK[b][0])
                        for a, b in KOSUL], axis=-1)
    baz = (z, firsat[:, :, 4], kotu, saldiri[:, :, 4], c < 1/16)
    assert all(np.array_equal(x, y) for x, y in zip(baz, k.besin(grup)))
    return baz, firsat[N:], saldiri[N:]


def dene(akim, arka, grup):
    (z, firsat, _, saldiri, merak), fs, sal = gida(grup)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    n = len(su)
    sat = np.arange(n)
    # B ve A boyunca kesintisiz tahmin. Mevcut fırsat ancak sonraki
    # kararı etkiler. Başlangıç değeri her koşulda aynıdır.
    oran = np.full(n, .5)
    for olay in firsat[:N]:
        oran += (olay-oran)/32
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        x, y, risk = m.gecmis(z, firsat, saldiri, merak, delta)
        w, v, _, _ = m.egit(x, y, firsat, grup)
        s[ad+"/B"] = y.sum(0)
        # B'nin gerçek sayımlarını kurtar. A başlangıcında her kol eşit.
        say = np.stack([2+(y[:, :, 3] & (z[:N] == j)).sum(0) for j in (0, 1)], 1)
        vur = np.stack([1+(y[:, :, 5] & (z[:N] == j)).sum(0) for j in (0, 1)], 1)
        assert np.array_equal(vur/say, risk)
        sekil = (n, len(KOSUL), len(AD))
        say = np.broadcast_to(say[:, None, None, :], sekil+(2,)).copy()
        vur = np.broadcast_to(vur[:, None, None, :], sekil+(2,)).copy()
        stok, enerji = np.full(sekil, 24), np.full(sekil, 12)
        sonuc = np.zeros(sekil+(8,), int)
        tahmin = np.broadcast_to(oran[:, None], (n, len(KOSUL))).copy()
        for i in range(N):
            t = N+i
            idx = (sat, slice(None), slice(None), z[t])
            r = vur[idx]/say[idx]
            temel = (stok <= 12) & ((r <= .5) | (stok <= 4))
            erken = (stok > 12) & (stok <= 18) & (enerji >= 8) & (r <= .5)
            vazgec = (stok >= 2) & (stok <= 4) & (enerji <= 6) & (r > .5)
            git = temel.copy()
            git[:, :, [1, 3, 5, 6]] |= erken[:, :, [1, 3, 5, 6]]
            git[:, :, [2, 3, 6]] &= ~vazgec[:, :, [2, 3, 6]]
            izin = tahmin < .5
            git[:, :, 8] = (temel[:, :, 8] | (erken[:, :, 8] & izin)) & ~vazgec[:, :, 8]
            erken[:, :, 9] &= izin
            for j in (4, 7, 9):
                xs = m.l.girdi(stok[:, :, j], enerji[:, :, j], r[:, :, j])
                h = np.tanh(np.einsum("nci,nkij->nckj", xs, w[:, :2, :3])+
                            w[:, None, :2, 3])
                p = (h*v[:, None, :2]).sum(-1)
                git[:, :, j] |= erken[:, :, j] & (p[:, :, 0] > m.ESIK)
                git[:, :, j] &= ~(vazgec[:, :, j] & (p[:, :, 1] < -m.ESIK))
            tahmin += (fs[i]-tahmin)/32
            baz = (temel | merak[t, :, None, None]) & fs[i, :, :, None]
            git = (git | merak[t, :, None, None]) & fs[i, :, :, None]
            if i == 0:
                assert np.array_equal(git[:, :, [1, 3, 4]], git[:, :, 5:8])
            def duz(a):
                return a.reshape(-1, len(AD))
            stok, enerji, olay = m.l.beden(duz(stok), duz(enerji), duz(git),
                                         sal[i].ravel(), np.repeat(delta[:, t], len(KOSUL)))
            stok, enerji = stok.reshape(sekil), enerji.reshape(sekil)
            olay = olay.reshape(sekil+(6,))
            sonuc[..., :6] += olay
            sonuc[..., 6] += git & ~baz
            sonuc[..., 7] += baz & ~git
            # Yalnız 5, 6 ve 7 numaralı kollarda gözlenen saldırı tahmini güncellenir.
            # Kural, ağ ağırlıkları ve karar eşikleri tüm sınama boyunca sabit.
            idx = (sat, slice(None), slice(5, 8), z[t])
            say[idx] += git[:, :, 5:8]
            vur[idx] += olay[:, :, 5:8, 5]
        assert np.array_equal(sonuc[..., 0], sonuc[..., 1]+sonuc[..., 2])
        assert np.array_equal(sonuc[..., 3], sonuc[..., 4]+sonuc[..., 5])
        assert np.array_equal(say[:, :, 5:8].sum(-1)-say[:, :, :3].sum(-1),
                              sonuc[:, :, 5:8, 3])
        assert not sonuc[:, :, [0, 2], 6].any()
        assert not sonuc[:, :, [0, 1, 5], 7].any()
        s[ad] = sonuc
    return s


def rapor(s):
    print(AD, "ölüm, enerji, açlık, yaklaşma, yemek, saldırı, erken git, vazgeç")
    for ad in k.DUNYA:
        b = s[ad+"/B"][:, 0].sum()
        print(ad, "ortak B ölümü", b)
        for i, (sik, risk) in enumerate(KOSUL):
            a = s[ad][:, i]
            print(ad, sik, risk, "A", a.sum(0).tolist())
            print("B+A ölüm", (a[:, :, 0].sum(0)+b).tolist())
            for x, y in ((1, 0), (2, 0), (3, 1), (4, 3), (5, 1), (6, 3), (7, 4), (8, 3), (9, 4), (8, 0), (9, 8)):
                f = a[:, x, 0]-a[:, y, 0]
                print(AD[x], AD[y], "fark/az/eşit/fazla", f.sum(),
                      (f < 0).sum(), (f == 0).sum(), (f > 0).sum())


def kos(grup):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(37, 46), default=[40])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("37–39, 40–42 veya 43–45 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    print("Gruplar", gs)
    rapor({a: np.concatenate([v[a] for v in veriler]) for a in veriler[0]})
