"""004X · Besinsiz görevde sınırlı doğrulama bütçesi ve aktarım."""
import argparse
import numpy as np
import DIBEKGOZ_004S as s

r, k, N = s.r, s.k, s.N
KOL = ("hemen", "rastgele", "zayıf sinyal", "olasılık referansı",
       "sıfır", "tam aktarım", "gizli aktarım", "sabit aktarım")
BUTCE = (2, 4, 8)
TUR, SORU = 64, 16


def ilk_ag(grup, b):
    rng = np.random.default_rng(9500000+grup)
    return [rng.normal(0, .45, (b, 5, 8)), np.zeros((b, 1, 8)),
            rng.normal(0, .08, (b, 8, 2)), np.zeros((b, 1, 2))]


def guncelle(w, m, v, x, hata, t):
    # Üç ağ, aynı tur sonu geri bildirimi. Dördüncü ağ güncellenmez.
    h, q = r.l.ileri(x, w)
    d = (k.j.h.f.r.lojit(q)-hata[:, None, :, None])/(2*SORU)
    d[:, 3] = 0
    dh = (d @ w[2].swapaxes(-1, -2))*(1-h*h)
    grad = (x.swapaxes(-1, -2) @ dh, dh.sum(2, keepdims=True),
            h.swapaxes(-1, -2) @ d, d.sum(2, keepdims=True))
    for a, b1, b2, g in zip(w, m, v, grad):
        b1[:] = .9*b1+.1*g
        b2[:] = .999*b2+.001*g*g
        a -= .025*(b1/(1-.9**t))/(np.sqrt(b2/(1-.999**t))+1e-8)


def sec(puan, butce):
    # Her kol en yüksek puanlı soruları doğrular.
    sira = (-puan).argsort(-1, kind="stable").argsort(-1)
    izin = sira < butce
    izin[:, 0] = False
    assert (izin[:, 1:].sum(-1) == butce).all()
    return izin


def gorev(eski, grup):
    b = len(eski[0])
    yeni = ilk_ag(grup, b)
    w = [np.stack((a, e, e if j < 2 else a, e), 1)
         for j, (a, e) in enumerate(zip(yeni, eski))]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    rng = np.random.default_rng(12000000+grup)
    rapor = []
    for t in range(TUR):
        # Sinyal gücü, kararlılık, gürültü, kaynak uyumu ve ölçüm yaşı.
        x = rng.uniform(-1, 1, (b, SORU, 5))
        guc, kar, gur, uyum, yas = x.transpose(2, 0, 1)
        risk = .5*k.j.h.f.r.lojit(-.55-1.6*guc-.7*kar+gur-uyum+.5*yas+.8*gur*yas)
        aday = rng.integers(2, size=risk.shape).astype(bool)
        xx = np.repeat(x[:, None], 4, 1)
        p = r.p.olasilik(w, xx)
        assert np.isfinite(p).all()
        if t == 0:
            assert np.array_equal(p[:, 1], p[:, 3])
        # Gerçek risk sadece ayrı, ayrıcalıklı referansın sıralamasında.
        puan = np.concatenate((np.stack((np.zeros_like(risk), rng.random(risk.shape),
                                         -guc, risk), 1), p), 1)
        karar = [sec(puan, u) for u in BUTCE]
        gercek = aday ^ (rng.random(risk.shape) < risk)
        hata = gercek != aday
        tur = []
        for izin in karar:
            yanit = np.where(izin, gercek[:, None], aday[:, None])
            dogru = (yanit == gercek[:, None]).sum(-1)
            gereksiz = (izin & ~hata[:, None]).sum(-1)
            assert np.array_equal(dogru-dogru[:, :1], izin.sum(-1)-gereksiz)
            tur.append(np.stack((dogru, gereksiz), -1))
        rapor.append(np.stack(tur, 1))
        if t < 32:
            guncelle(w, m, v, xx, hata, t+1)
            if t == 31:
                sabit = [a.copy() for a in w]
    assert all(np.array_equal(a, c) and np.array_equal(a[:, 3], e)
               for a, c, e in zip(w, sabit, eski))
    return np.stack(rapor, 1), w


def dene(akim, arka, grup):
    z, merak, dunya = s.ortamlar(grup)
    f, sal = dunya[4]
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    ad = k.DUNYA[0]
    d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
    delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
    ag, *durum = r.gecmis(delta, z, f[:N], sal, merak, grup)
    eski = [a[:, 2].copy() for a in ag]
    say, w = gorev(eski, grup)
    # Aynı kaynak riskleri ve test akışında 004T'nin 0,75 eşiğine dön.
    import DIBEKGOZ_004T as t
    donus = []
    for j, eski_cikis in ((3, False), (1, False), (2, False), (0, False), (1, True), (2, True)):
        kopya = [a.copy() for a in ag]
        for i, (a, h) in enumerate(zip(kopya, w)):
            a[:, 2] = h[:, 3 if eski_cikis and i >= 2 else j]
        v, _ = t.test(delta, z, merak, f, sal, (kopya, *durum))
        donus.append(v[:, 5])
    return dict(say=say, donus=np.stack(donus, 1))


def rapor(veriler):
    a, d = [np.concatenate([v[ad] for v in veriler]) for ad in ("say", "donus")]
    print(KOL)
    idx = np.random.default_rng(40075).integers(len(a), size=(10000, len(a)))
    def fark(u, i, j):
        z = u[:, i]-u[:, j]
        print(i, "eksi", j, round(z.sum(), 3),
              np.percentile(z[idx].sum(1), [2.5, 97.5]).round(2))
    for isim, kes in (("ilk 8", slice(0, 8)), ("test", slice(32, 64))):
        for j, butce in enumerate(BUTCE):
            y = a[:, kes, j]
            print(isim, butce, "doğru %", (100*y[..., 0].mean((0, 1))/SORU).round(3))
            if j == 1:
                print("doğru ve gereksiz", y.sum((0, 1)))
                for i, ref in ((5, 4), (6, 4), (5, 2), (4, 2), (5, 7)):
                    fark(y[..., 0].sum(1), i, ref)
    print("Dönüş: eski, tam, gizli, sıfır, tam+eski çıkış, gizli+eski çıkış", d.sum(0))
    for i in (1, 2, 3, 4, 5):
        fark(d[..., 0], i, 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(73, 74, 75), default=[73, 74, 75])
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
            np.savez_compressed(f"004X_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
