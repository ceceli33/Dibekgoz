"""004Q · Eşit sayıda besin fırsatı, farklı zaman düzenleri."""
import argparse
import numpy as np
import DIBEKGOZ_004P as p

o, k, l, N = p.o, p.k, p.l, p.N
kararlar = o.kararlar
KOL = ("004N", "formül", "sıklık-0625", "sıklık-10", "süre-0625", "süre-10")
DIZI = ("düzenli", "rastgele", "kümeli")
ESIK = np.array([o.ESIK, p.SECILEN])


def firsat(grup, b, aralik):
    rng = np.random.default_rng(9900000+10*grup+aralik)
    t = np.arange(2*N)[:, None]
    duzen = (t+rng.integers(aralik, size=b)) % aralik == 0
    kume = (t+rng.integers(4*aralik, size=b)) % (4*aralik) < 4
    # Her yarıda sabit sayı, yerine koymadan bağımsız iki çekiliş.
    rast = rng.random((2, N, b)).argsort(1).argsort(1) < N//aralik
    f = np.stack((duzen, rast.reshape(2*N, b), kume), -1)
    assert (f.reshape(2, N, b, 3).sum(1) == N//aralik).all()
    return f


def zaman(ara):
    return np.minimum(ara, 16)/8-1


def hedef(f):
    return ~np.lib.stride_tricks.sliding_window_view(f[1:], 4, axis=0).any(-1)


def egit(x, hedef, maske, grup):
    # Ağ başına 5-8-2, 66 parametre. Aynı ilk değerler, bireyler arası paylaşım yok.
    b = x.shape[0]
    rng = np.random.default_rng(9500000+grup)
    w = [rng.normal(0, .45, (b, 1, 5, 8)), np.zeros((b, 1, 1, 8)),
         rng.normal(0, .08, (b, 1, 8, 2)), np.zeros((b, 1, 1, 2))]
    w = [np.repeat(a, 2, axis=1) for a in w]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    x = np.repeat(x[:, None], 2, 1)
    x[:, 0, :, 4] = 0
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
    xx = []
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
        say[sat, z[i]] += git
        vur[sat, z[i]] += y[:, 5]
        oran += (f[i]-oran)/32
    y = hedef(f).T[:, None, :, None]
    w = egit(np.stack(xx, 1)[:, :-4], y, np.ones((b, 2, N-4, 2)), grup)
    return w, vur/say, oran, ara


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
                w, risk, oran, ara = gecmis(delta, z, f[:N], sal, merak, grup)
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
                    xx = x[:, [[0, 2, 3], [0, 4, 5]]]
                    xx[:, 0, :, 4] = 0
                    prob = p.olasilik(w, xx)
                    form = (1-oran)**4
                    tahmin.append(np.column_stack((form, prob[:, :, 0])))
                    uygun.append(erken[:, 0] & f[t] & ~merak[t])
                    izin = np.column_stack((oran < .5, form > p.SECILEN,
                                            (prob[:, :, 1:] > ESIK).reshape(b, 4)))
                    git = (baz | (erken & izin) | merak[t, :, None]) & f[t, :, None]
                    stok, enerji, y = l.beden(stok, enerji, git, sal[t], delta[:, t])
                    kayit.append(y)
                    ara = np.where(f[t], 0, ara+1)
                    oran += (f[t]-oran)/32
                assert all(np.array_equal(a, c) for a, c in zip(once, w+[risk]))
                h = (np.stack(tahmin)[:-4]-hedef(f[N:])[..., None])**2
                m = np.stack(uygun)[:-4, :, None]
                key = f"{ad}/{aralik}/{j}/"
                s[key+"h"] = np.column_stack((h.mean(0), (h*m).sum(0), m.sum(0)))
                v = np.stack(kayit).sum(0)
                assert np.array_equal(v[:, :, 0], v[:, :, 1]+v[:, :, 2])
                s[key+"v"] = v
    return s


def rapor(veriler):
    def al(son):
        return np.array([[[np.concatenate([v[f"{ad}/{a}/{j}/{son}"] for v in veriler])
                           for ad in k.DUNYA] for a in (8, 4)] for j in range(3)])
    v, h = al("v"), al("h")
    print(KOL, "ölüm, enerji, açlık, yaklaşma, yemek, darbe")
    print("Brier sırası formül, sıklık, süre")
    n = v.shape[3]
    idx = np.random.default_rng(40054).integers(n, size=(10000, n))
    for j, isim in enumerate(DIZI+("tümü",)):
        sec = slice(j, j+1) if j < 3 else slice(None)
        kayip = v[sec].sum((0, 1, 2))
        c = h[sec].sum((0, 1, 2, 3))
        print(isim, "Brier", h[sec, ..., :3].mean((0, 1, 2, 3)).round(6),
              "karar", (c[3:6]/c[6]).round(6), "olay", int(c[6]))
        print(kayip.sum(0))
        for i, r in ((5, 3), (4, 2), (5, 0), (5, 1)):
            fark = kayip[:, i, :3]-kayip[:, r, :3]
            print(KOL[i], "eksi", KOL[r], fark.sum(0),
                  np.percentile(fark[idx].sum(1), [2.5, 97.5], axis=0).T.tolist())
        if j < 3:
            for a, u in zip((64, 128), v[j]):
                print(a, "fırsat", u.sum((0, 1))[:, :3].tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(52, 53, 54), default=[52, 53, 54])
    gs = parser.parse_args().grup
    if len(set(gs)) != len(gs):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in gs:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        veriler.append(dene(akim, arka, grup))
    rapor(veriler)
