"""004Y · Besin ve doğrulama arasında iki ayrı çıkışla dönüş."""
import argparse
import numpy as np
import DIBEKGOZ_004X as x
from DIBEKGOZ_004X import r, k, N, s, SORU
from DIBEKGOZ_004R import kararlar, zaman, l, etiket

KOL = ("tek", "sabit", "ortak", "dönüşte sabit", "bağımsız")
M = len(KOL)


def tekrar(delta, z, f, sal, merak, grup):
    b = len(delta)
    sat = np.arange(b)
    stok, enerji = np.full(b, 24), np.full(b, 12)
    say, vur = np.full((b, 2), 2.), np.ones((b, 2))
    oran = np.full(b, .5)
    rng = np.random.default_rng(9600000+grup)
    xx, sonuc = [], []
    ara = np.zeros(b)
    for i in range(N):
        r = vur[sat, z[i]]/say[sat, z[i]]
        xx.append(np.column_stack((l.girdi(stok, enerji, r), 2*oran-1, zaman(ara))))
        baz, erken = kararlar(stok, enerji, r)
        ara = np.where(f[i], 0, ara+1)
        git = (baz | (erken & (rng.random(b) < .5)) | merak[i]) & f[i]
        stok, enerji, y = l.beden(stok[:, None], enerji[:, None], git[:, None],
                                  sal[i], delta[:, i])
        stok, enerji, y = stok[:, 0], enerji[:, 0], y[:, 0]
        sonuc.append(y)
        say[sat, z[i]] += git
        vur[sat, z[i]] += y[:, 5]
        oran += (f[i]-oran)/32

    label = etiket(f, np.stack(sonuc)).transpose(1, 2, 0)[..., None]
    return np.stack(xx, 1)[:, :-4], label[:, 2, :, 0]


def guncelle(w, m, v, x, hata, t, kilit):

    h, q = r.l.ileri(x, w)
    d = (k.j.h.f.r.lojit(q)-hata[:, None, :, None])/(2*x.shape[2])

    dh = (d @ w[2].swapaxes(-1, -2))*(1-h*h)
    dh[:, kilit] = 0
    grad = (x.swapaxes(-1, -2) @ dh, dh.sum(2, keepdims=True),
            h.swapaxes(-1, -2) @ d, d.sum(2, keepdims=True))
    for a, b1, b2, g in zip(w, m, v, grad):
        b1[:] = .9*b1+.1*g
        b2[:] = .999*b2+.001*g*g
        a -= .025*(b1/(1-.9**t))/(np.sqrt(b2/(1-.999**t))+1e-8)


def kontrol(w, grup, ek=False):
    # İlk 32 tur eğitim. Son 32 turda yalnız puanla.
    b = len(w[0])
    rng = np.random.default_rng((13000000 if ek else 12000000)+grup)
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    denetim = []
    for t in range(32 if ek else 64):
        girdi = rng.uniform(-1, 1, (b, SORU, 5))
        guc, kar, gur, uyum, yas = girdi.transpose(2, 0, 1)
        risk = .5*k.j.h.f.r.lojit(-.55-1.6*guc-.7*kar+gur-uyum+.5*yas+.8*gur*yas)
        rng.integers(2, size=risk.shape)  # 004X aday bitleri
        rng.random(risk.shape)  # rastgele kontrol
        xx = np.repeat(girdi[:, None], M, 1)
        hata = rng.random(risk.shape) < risk
        if not ek and t < 32:
            guncelle(w, m, v, xx, hata, t+1, [1])
        else:
            denetim.append((xx, hata))
    return denetim


def puan(w, denetim):
    say = 0
    for xx, hata in denetim:
        p = r.p.olasilik(w, xx)
        assert np.isfinite(p).all()
        izin = (-p).argsort(-1, kind="stable").argsort(-1) < 4
        assert (izin.sum(-1) == 4).all()
        say += (izin | ~hata[:, None]).sum(-1)
    return say


def besin(w, delta, z, merak, f, sal, durum):
    risk, oran, ara, _ = [a.copy() for a in durum]
    b = len(risk)
    stok = np.full((b, M), 24)
    enerji = np.full_like(stok, 12)
    sonuc = []
    for t in range(N, 2*N):
        tehlike = np.broadcast_to(risk[np.arange(b), z[t], None], stok.shape)
        baz, erken = kararlar(stok, enerji, tehlike)
        xx = np.concatenate((l.girdi(stok, enerji, tehlike),
            np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None], (b, M, 2))), -1)
        p = r.p.olasilik(w, xx[:, :, None])[:, :, 0]
        assert np.isfinite(p).all()
        git = (baz | (erken & (p > .75)) | merak[t, :, None]) & f[t, :, None]
        stok, enerji, y = l.beden(stok, enerji, git, sal[t], delta[:, t])
        sonuc.append(y)
        ara = np.where(f[t], 0, ara+1)
        oran += (f[t]-oran)/32
    return np.stack(sonuc).sum(0)


def dene(akim, arka, grup):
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
    # A çıkışı ayrı tutulur. Tek çıkış kolunda aynı parametreler kullanılır.
    w = [np.stack((e, e if i < 2 else a, e if i < 2 else a,
                   e if i < 2 else a, a), 1) for i, (e, a) in enumerate(zip(eski, yeni))]
    denetim = kontrol(w, grup)
    b1 = puan(w, denetim)
    ek = kontrol(w, grup, ek=True)
    ek1 = puan(w, ek)
    a_ag = [h.copy() for h in w]
    for i, e in enumerate(eski):
        a_ag[i][:, 4] = e
        if i >= 2:
            a_ag[i][:, 1:] = e[:, None]
    assert all(np.array_equal(a[:, 1], e) for a, e in zip(a_ag, eski))
    a1 = besin(a_ag, delta, z, merak, f, sal, durum)
    assert np.array_equal(a1[:, 1], a1[:, 4]) and np.array_equal(a1[:, 2], a1[:, 3])
    # A dönüşünde yalnız ilk eğitim geçmişini tekrar et. Testten örnek alma.
    xx, hedef = tekrar(delta, z, f[:N], sal, merak, grup)
    m, v = ([np.zeros_like(a) for a in a_ag] for _ in range(2))
    for t in range(1, 9):
        guncelle(a_ag, m, v, np.repeat(xx[:, None], M, 1), hedef, t, [1, 3])
    a2 = besin(a_ag, delta, z, merak, f, sal, durum)
    for i, h in enumerate(w):
        h[:, 0] = a_ag[i][:, 0]
        if i < 2:
            h[:, 1:4] = a_ag[i][:, 1:4]
    b2 = puan(w, denetim)
    assert np.array_equal(b1[:, 2], b1[:, 3])
    assert np.array_equal(b1[:, [1, 3, 4]], b2[:, [1, 3, 4]])
    ek2 = puan(w, ek)
    assert np.array_equal(ek1[:, [1, 3, 4]], ek2[:, [1, 3, 4]])
    return dict(a1=a1, a2=a2, b1=b1, b2=b2, ek1=ek1, ek2=ek2)


def rapor(veriler):
    a1, a2, b1, b2 = [np.concatenate([v[ad] for v in veriler])
                      for ad in ("a1", "a2", "b1", "b2")]
    print(KOL)
    for a, b in ((a1, b1), (a2, b2)):
        print("Besin ölüm, enerji, açlık, yaklaşma, yemek, darbe", a.sum(0))
        print("Doğrulama doğru ve yüzde", b.sum(0), (100*b.mean(0)/512).round(4))
    idx = np.random.default_rng(40078).integers(len(b1), size=(10000, len(b1)))

    def fark(ad, d):
        print(ad, d.sum(), np.percentile(d[idx].sum(1), [2.5, 97.5]))

    ilk, son = [np.concatenate([v[ad] for v in veriler]) for ad in ("ek1", "ek2")]
    print("Ek soru paneli", ilk.sum(0), son.sum(0))
    for i, ad in enumerate(KOL):
        print(ad)
        fark("Ek doğrulama değişimi", son[:, i]-ilk[:, i])
        fark("İlk besin dönüşü eksi eski", a1[:, i, 0]-a1[:, 4, 0])
        fark("Tekrar sonrası ölüm eksi eski", a2[:, i, 0]-a1[:, 4, 0])
        fark("Doğrulama değişimi", b2[:, i]-b1[:, i])
        fark("Son doğrulama eksi bağımsız", b2[:, i]-b2[:, 4])
    fark("Son ölüm dönüşte sabit eksi ortak", a2[:, 3, 0]-a2[:, 2, 0])
    fark("Son doğrulama dönüşte sabit eksi ortak", b2[:, 3]-b2[:, 2])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(76, 77, 78), default=[76, 77, 78])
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
            np.savez_compressed(f"004Y_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
