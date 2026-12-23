"""004R · Karar anı eğitimi ve başarılı beslenme hedefi."""
import argparse
import numpy as np
from DIBEKGOZ_004Q import (k, o, l, p, N, DIZI, firsat, kararlar, zaman, hedef)

KOL = ("004N", "fırsat-tümü", "fırsat-karar", "yemek-tümü", "yemek-karar")


def etiket(f, y):
    # t anında ölüm ve t+1..t+4 arasındaki ölümler yeni bedenden ödül taşımaz.
    pencere = np.lib.stride_tricks.sliding_window_view
    canli = ~np.logical_or.accumulate(pencere(y[..., 0], 5, axis=0), axis=-1)[..., 1:]
    yemek = pencere(y[1:, :, 4], 4, axis=0)
    assert not (y[..., 4] & ~f).any()
    yok = hedef(f)
    ac = ~(canli & yemek).any(-1)
    assert not (yok & ~ac).any()
    return np.stack((yok, yok, ac, ac), -1)


def egit(x, hedef, maske, grup):
    # Ağ başına 5-8-2, 66 parametre. Aynı ilk değerler, bireyler arası paylaşım yok.
    b = x.shape[0]
    rng = np.random.default_rng(9500000+grup)
    w = [rng.normal(0, .45, (b, 1, 5, 8)), np.zeros((b, 1, 1, 8)),
         rng.normal(0, .08, (b, 1, 8, 2)), np.zeros((b, 1, 1, 2))]
    w = [np.repeat(a, 4, axis=1) for a in w]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    x = np.repeat(x[:, None], 4, 1)
    maske = maske/np.maximum(1, maske.sum((2, 3), keepdims=True))
    for t in range(1, 41):
        h, q = l.ileri(x, w)
        hata = (k.j.h.f.r.lojit(q)-hedef)*maske
        dh = (hata @ w[2].swapaxes(-1, -2))*(1-h*h)
        grad = (x.swapaxes(-1, -2) @ dh, dh.sum(2, keepdims=True),
                h.swapaxes(-1, -2) @ hata, hata.sum(2, keepdims=True))
        for a, b1, b2, d in zip(w, m, v, grad):
            b1[:] = .9*b1+.1*d
            b2[:] = .999*b2+.001*d*d
            a -= .025*(b1/(1-.9**t))/(np.sqrt(b2/(1-.999**t))+1e-8)
    assert all(np.isfinite(a).all() for a in w)
    return w


def gecmis(delta, z, f, sal, merak, grup):
    b = len(delta)
    sat = np.arange(b)
    stok, enerji = np.full(b, 24), np.full(b, 12)
    say, vur = np.full((b, 2), 2.), np.ones((b, 2))
    oran = np.full(b, .5)
    rng = np.random.default_rng(9600000+grup)
    xx, sonuc, sec = [], [], []
    ara = np.zeros(b)
    for i in range(N):
        r = vur[sat, z[i]]/say[sat, z[i]]
        xx.append(np.column_stack((l.girdi(stok, enerji, r), 2*oran-1, zaman(ara))))
        baz, erken = kararlar(stok, enerji, r)
        sec.append(erken & f[i] & ~merak[i])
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
    m = np.ones((b, 4, N-4, 2))
    m[:, 1::2] = np.stack(sec)[:-4].T[:, None, :, None]
    adet = m[:, 1, :, 0].sum(1)
    w = egit(np.stack(xx, 1)[:, :-4], label, m, grup)
    return w, vur/say, oran, ara, adet


def dene(akim, arka, grup):
    (z, _, _, sal, merak), _, _ = o.n.gida(grup)
    b = len(akim[0])
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        for aralik in (8, 4):
            for j, f in enumerate(firsat(grup, b, aralik).transpose(2, 0, 1)):
                w, risk, oran, ara, adet = gecmis(delta, z, f[:N], sal, merak, grup)
                once = [a.copy() for a in w+[risk]]
                stok = np.full((b, len(KOL)), 24)
                enerji = np.full_like(stok, 12)
                kayit, tahmin, uygun = [], [], []
                for t in range(N, 2*N):
                    r = np.broadcast_to(risk[np.arange(b), z[t], None], stok.shape)
                    baz, erken = kararlar(stok, enerji, r)
                    x = np.concatenate((l.girdi(stok, enerji, r),
                        np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None],
                                        stok.shape+(2,))), -1)
                    # Ortak 004N bedeniyle tahmin puanı, kendi bedeniyle karar.

                    xx = np.stack((np.repeat(x[:, :1], 4, axis=1), x[:, 1:]), axis=2)
                    prob = p.olasilik(w, xx)
                    tahmin.append(prob[:, :, 0])
                    uygun.append(erken[:, 0] & f[t] & ~merak[t])
                    izin = np.column_stack((oran < .5, prob[:, :, 1] > p.SECILEN))
                    # Örneksiz karar ağları eğitilmez, 004N kuralını kullanır.
                    izin[adet == 0, 2::2] = izin[adet == 0, :1]
                    git = (baz | (erken & izin) | merak[t, :, None]) & f[t, :, None]
                    stok, enerji, y = l.beden(stok, enerji, git, sal[t], delta[:, t])
                    kayit.append(y)
                    ara = np.where(f[t], 0, ara+1)
                    oran += (f[t]-oran)/32
                assert all(np.array_equal(a, c) for a, c in zip(once, w+[risk]))

                y = np.stack(kayit)
                h = (np.stack(tahmin)[:-4]-etiket(f[N:], y[:, :, 0]))**2
                m = np.stack(uygun)[:-4, :, None]
                m = m & (adet[:, None] > 0)
                key = f"{ad}/{aralik}/{j}/"
                s[key+"h"] = np.column_stack(((h*m).sum(0), m.sum(0), adet))
                v = y.sum(0)
                assert np.array_equal(v[:, :, 0], v[:, :, 1]+v[:, :, 2])
                assert (v[adet == 0, 2::2] == v[adet == 0, :1]).all()
                s[key+"v"] = v
    return s


def rapor(veriler):
    def al(son):
        return np.array([[[np.concatenate([v[f"{ad}/{a}/{j}/{son}"] for v in veriler])
                           for ad in k.DUNYA] for a in (8, 4)] for j in range(3)])
    v, h = al("v"), al("h")
    print("004N ile yemek-tümü arasında farklı koşul sayısı", (v[..., 0, :] != v[..., 3, :]).any(-1).sum())
    print(KOL, "ölüm, enerji, açlık, yaklaşma, yemek, darbe")
    n = v.shape[3]
    idx = np.random.default_rng(40057).integers(n, size=(10000, n))
    for j, isim in enumerate(DIZI+("tümü",)):
        sec = slice(j, j+1) if j < 3 else slice(None)
        kayip = v[sec].sum((0, 1, 2))
        c = h[sec].sum((0, 1, 2, 3))
        say = h[sec, ..., -1]
        print(isim, "eğitim medyanı, boş, toplam", np.median(say), (say == 0).sum(), say.size)
        print("004N kararlarında Brier", (c[:4]/max(1, c[4])).round(6), int(c[4]))
        print(kayip.sum(0))
        if j < 3:
            for a, u in zip((64, 128), v[j]):
                print(a, "fırsat", u.sum((0, 1))[:, :3].tolist())
            continue
        for i, r in ((2, 1), (3, 1), (4, 1), (4, 3), (4, 2), (4, 0), (3, 0)):
            fark = kayip[:, i, :3]-kayip[:, r, :3]
            print(KOL[i], "eksi", KOL[r], fark.sum(0),
                  np.percentile(fark[idx].sum(1), [2.5, 97.5], axis=0).T.tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(55, 56, 57), default=[55, 56, 57])
    gs = parser.parse_args().grup
    if len(set(gs)) != len(gs):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in gs:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        veriler.append(dene(akim, arka, grup))
    rapor(veriler)
