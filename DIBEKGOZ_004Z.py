"""004Z · Tek gözlemden görev çıkışı seçimi ve biçim kontrolleri."""
import argparse
import numpy as np
from DIBEKGOZ_004Y import (r, k, N, s, x, M, kontrol, tekrar, guncelle,
                           kararlar, zaman, l)

KOL = ("doğru", "hep A", "hep B", "rastgele", "öğrenen", "yuvarlak",
       "ızgara", "yuvarlak ızgara", "ilk girdi yok")
C = len(KOL)


def yuvarla(x):
    return np.rint(4*x)/4


def istatistik(a, b):
    # Eğitimde görev kimliği bilinir. Eşit öncüllü Gauss saf Bayes.
    h = np.stack((a, b), 1)
    return h.mean(2), np.maximum(h.var(2), .01)


def b_sec(x, param):
    ort, var = param
    maliyet = (np.log(var)+(x[:, None]-ort)**2/var).sum(-1)
    return maliyet[:, 1] < maliyet[:, 0]


def izgara(x):
    # Stok/12-1 olarak kodlanamıyorsa B.
    return np.abs(x[:, 0]*12-np.rint(x[:, 0]*12)) > 1e-9


def ogret(akim, arka, grup):
    z, merak, dunya = s.ortamlar(grup)
    f, sal = dunya[4]
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    ad = k.DUNYA[0]
    d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
    delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
    ag, *durum = r.gecmis(delta, z, f[:N], sal, merak, grup)
    eski = [a[:, 2].copy() for a in ag]
    b = len(z[0])
    yeni = x.ilk_ag(grup, b)
    # 004Y ile aynı eğitim sırası. Testte yalnız dördüncü kol kullanılır.
    w = [np.stack((e, e if i < 2 else a, e if i < 2 else a,
                   e if i < 2 else a, a), 1) for i, (e, a) in enumerate(zip(eski, yeni))]
    denetim = kontrol(w, grup)
    a_ag = [h.copy() for h in w]
    for i, e in enumerate(eski):
        a_ag[i][:, 4] = e
        if i >= 2:
            a_ag[i][:, 1:] = e[:, None]
    assert all(np.array_equal(a[:, 1], e) for a, e in zip(a_ag, eski))
    # A dönüşünde yalnız ilk eğitim geçmişini tekrar et. Testten örnek alma.
    xx, hedef = tekrar(delta, z, f[:N], sal, merak, grup)
    m, v = ([np.zeros_like(a) for a in a_ag] for _ in range(2))
    for t in range(1, 9):
        guncelle(a_ag, m, v, np.repeat(xx[:, None], M, 1), hedef, t, [1, 3])
    wa = [a[:, 3] for a in a_ag]
    wb = [a[:, 3] for a in w]
    assert all(np.array_equal(i, j) for i, j in zip(wa[:2], wb[:2]))
    # B eğitim dağılımından ayrı, etiketi bilinen 508 giriş. Testten örnek yok.
    rng = np.random.default_rng(14000000+grup)
    egB = rng.uniform(-1, 1, xx.shape)
    param = istatistik(xx, egB), istatistik(yuvarla(xx), yuvarla(egB))
    return delta, z, f, sal, merak, durum, denetim, wa, wb, param


def dene(akim, arka, grup):
    delta, z, f, sal, merak, durum, denetim, wa, wb, param = ogret(akim, arka, grup)
    risk, oran, ara, _ = durum
    oran, ara = oran.copy(), ara.copy()
    b = len(z[0])
    sat = np.arange(b)
    bx = np.concatenate([a[:, 0] for a, _ in denetim], 1)
    hata = np.concatenate([h for _, h in denetim], 1)
    rng = np.random.default_rng(15000000+grup)
    # Her bireye ayrı, dengeli ve rastgele bir akış. Görev içi sıra korunur.
    akis = rng.random((b, 2*N)).argsort(1) < N
    ia, ib = np.zeros(b, int), np.zeros(b, int)
    stok, enerji = np.full((b, C), 24), np.full((b, C), 12)
    puan = np.zeros((b, N, C))
    beden = np.zeros((b, C, 6), int)
    secimler = []
    for B in akis.T:
        t = N+np.minimum(ia, N-1)
        u = np.minimum(ib, N-1)
        risk_t = np.broadcast_to(risk[sat, z[t, sat], None], stok.shape)
        xa = np.concatenate((l.girdi(stok, enerji, risk_t),
             np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None], (b, C, 2))), -1)
        g = np.where(B[:, None, None], bx[sat, u, None], xa)
        # B yalnız doğru seçim kontrolünde seçiciye verilir.
        sec = np.column_stack((B, np.zeros(b, bool), np.ones(b, bool), rng.random(b) < .5,
              b_sec(g[:, 4], param[0]), b_sec(yuvarla(g[:, 5]), param[1]),
              izgara(g[:, 6]), izgara(yuvarla(g[:, 7])),
              b_sec(yuvarla(g[:, 8, 1:]), tuple(a[..., 1:] for a in param[1]))))
        secimler.append(sec)
        p = np.where(sec, r.p.olasilik(wb, g), r.p.olasilik(wa, g))
        assert np.isfinite(p).all()
        puan[B, u[B]] = p[B]
        baz, erken = kararlar(stok, enerji, risk_t)
        olay = f[t, sat]
        git = (baz | (erken & (p > .75)) | merak[t, sat, None]) & olay[:, None]
        st, en, v = l.beden(stok, enerji, git, sal[t, sat], delta[sat, t])
        stok[~B], enerji[~B] = st[~B], en[~B]
        beden[~B] += v[~B]
        ara[~B] = np.where(olay[~B], 0, ara[~B]+1)
        oran[~B] += (olay[~B]-oran[~B])/32
        ia += ~B
        ib += B
    assert (ia == N).all() and (ib == N).all()
    # B bütçesi sıra korunarak 16 aday başına dört. Seçici blokları görmez.
    izin = (-puan.reshape(b, 32, 16, C)).argsort(2, kind="stable").argsort(2) < 4
    assert (izin.sum(2) == 4).all()
    dogru = (izin.reshape(b, N, C) | ~hata[..., None]).sum(1)
    yanlis = np.stack(secimler, 1) != akis[..., None]
    gecis = np.zeros_like(akis)
    gecis[:, 1:] = akis[:, 1:] != akis[:, :-1]
    assert not yanlis[:, :, 0].any()
    assert np.array_equal(yanlis[:, :, 7], yanlis[:, :, 1])
    return dict(beden=beden, dogru=dogru, hata=yanlis.sum(1),
                a=(yanlis & ~akis[..., None]).sum(1),
                gecis=(yanlis & gecis[..., None]).sum(1), adet=gecis.sum(1))


def rapor(veriler):
    v, d, h, a, g, adet = [np.concatenate([s[i] for s in veriler])
                           for i in ("beden", "dogru", "hata", "a", "gecis", "adet")]
    print(KOL, "geçiş", adet.sum())
    print("A ve B hata", a.sum(0), (h-a).sum(0))
    print("seçim %", (100*(1-h.mean(0)/(2*N))).round(3))
    print("geçiş hatası", g.sum(0), "geçiş doğru %", (100*(1-g.sum(0)/adet.sum())).round(3))
    print("ölüm, enerji, açlık, yaklaşma, yemek, darbe", v.sum(0))
    print("doğru", d.sum(0), (100*d.mean(0)/N).round(3))
    idx = np.random.default_rng(40081).integers(len(d), size=(10000, len(d)))
    for i, j in ((4, 0), (5, 0), (4, 3), (5, 3), (5, 4), (8, 5)):
        print(KOL[i], "eksi", KOL[j], "ölüm / doğru")
        for t in (v[..., 0], d):
            z = t[:, i]-t[:, j]
            print(z.sum(), np.percentile(z[idx].sum(1), [2.5, 97.5]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(79, 80, 81), default=[79, 80, 81])
    parser.add_argument("--kaydet", action="store_true")
    args = parser.parse_args()
    if len(set(args.grup)) != len(args.grup):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in args.grup:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        veri = dene(akim, arka, grup)
        if args.kaydet:
            np.savez_compressed(f"004Z_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
