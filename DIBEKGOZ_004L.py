"""004L · Eşit deneyim ve bireysel besin kararı. Python 3.10+, NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004K as k

AD = ("004K", "tok", "aç eşit", "tok eşit", "ortak sabit", "ölüm ağı",
      "karışık hedef", "kaynak ağı", "kaynak ters")
N = 512


def beden(stok, enerji, git, saldiri, delta, tok=False):
    darbe = git & saldiri[:, None]
    yemek = git & ~darbe
    stok = np.minimum(24, stok-1+12*yemek)
    if tok:
        stok[:, 1] = 24
    enerji = np.minimum(12, enerji+delta[:, None]-6*darbe)
    bit = enerji <= 0
    ac = (stok <= 0) & ~bit
    olum = bit | ac
    enerji[olum], stok[olum] = 12, 24
    return stok, enerji, np.stack((olum, bit, ac, git, yemek, darbe), -1)


def girdi(stok, enerji, risk):
    return np.stack((stok/12.-1, enerji/6.-1, 2*risk-1), -1)


def ileri(x, w):
    gizli = np.tanh(x @ w[0]+w[1])
    return gizli, gizli @ w[2]+w[3]


def egit(x, git, uygun, hedef, rng):
    # Ayrı ağırlıklar, her başlangıcın yalnız kendi örnekleri. Üç bağımsız
    # hedef aynı ilk ağırlıkları paylaşır. Denenmeyen eyleme etiket verilmez.
    n = len(x)
    w = [rng.normal(0, .45, (n, 3, 8)), np.zeros((n, 1, 8)),
         rng.normal(0, .08, (n, 8, 2)), np.zeros((n, 1, 2))]
    w = [np.tile(a, (3, 1, 1)) for a in w]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    maske = np.stack((~git, git), -1)*uygun[:, :, None]
    maske = maske/np.maximum(1, maske.sum((1, 2), keepdims=True))
    maske = np.tile(maske, (3, 1, 1))
    x = np.tile(x, (3, 1, 1))
    for t in range(1, 49):
        h, q = ileri(x, w)
        hata = (q-hedef[:, :, None])*maske
        dh = (hata @ w[2].swapaxes(1, 2))*(1-h*h)
        grad = (x.swapaxes(1, 2) @ dh, dh.sum(1, keepdims=True),
                h.swapaxes(1, 2) @ hata, hata.sum(1, keepdims=True))
        for a, b, c, d in zip(w, m, v, grad):
            b[:] = .9*b+.1*d
            c[:] = .999*c+.001*d*d
            a -= .025*(b/(1-.9**t))/(np.sqrt(c/(1-.999**t))+1e-8)
    assert all(np.isfinite(a).all() for a in w)
    return w


def dene(akim, arka, grup):
    z, firsat, kotu, saldiri, merak = k.besin(grup)
    n = len(akim[0])
    sat = np.arange(n)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        rng = np.random.default_rng(9300000+grup)
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        stok = np.full((n, 3), 24)
        enerji = np.full_like(stok, 12)
        say = np.full((n, 3, 2), 2.)
        vur = np.ones_like(say)
        kayit, girdiler, kaynak = [], [], []
        for i in range(N):
            r = vur[sat, :, z[i]]/say[sat, :, z[i]]
            git = ((stok <= 12) & ((r <= .5) | (stok <= 4))) | merak[i, :, None]
            # Üçüncü geçmiş: fırsatlarda bağımsız %35 yaklaşma.
            git[:, 2] = rng.random(n) < .35
            git &= firsat[i, :, None]
            girdiler.append(girdi(stok[:, 2], enerji[:, 2], r[:, 2]))
            once = stok[:, 2].copy()
            stok, enerji, v = beden(stok, enerji, git, saldiri[i], delta[:, i], True)
            say[sat, :, z[i]] += git
            vur[sat, :, z[i]] += v[:, :, 5]
            kayit.append(v)
            # Yardımcı hedef: alınabilen besin payı, saldırı ve ölüm maliyeti.
            kaynak.append(v[:, 2, 4]*np.minimum(12, 25-once)/12-v[:, 2, 5]-v[:, 2, 0])
        y = np.stack(kayit)
        s[ad+"/B"] = y.sum(0)
        # Bittiğinde iki gerçek geçmişin ilk min(n_aç,n_tok) yaklaşmasını al.
        # Eşitlenen sayılar A'da aynı sabit karar kuralına verilir.
        yak = y[:, :, :2, 3]
        limit = yak.sum(0).min(1)
        al = yak & (yak.cumsum(0) <= limit[None, :, None])
        assert np.array_equal(al.sum(0)[:, 0], al.sum(0)[:, 1])
        es = np.stack([(al & (z[:N] == j)[:, :, None]).sum(0) for j in (0, 1)], -1)
        ev = np.stack([(al & (z[:N] == j)[:, :, None] & saldiri[:N, :, None]).sum(0)
                       for j in (0, 1)], -1)
        s[ad+"/eşit"] = es
        risk = np.concatenate((vur[:, :2]/say[:, :2], (1+ev)/(2+es),
                               np.repeat(vur[:, 2:]/say[:, 2:], 5, axis=1)), 1)
        # Yalnız B'den, kararla başlayan 12 adımda en az bir ölüm.
        olum = np.lib.stride_tricks.sliding_window_view(y[:, :, 2, 0], 12, axis=0).any(-1)
        uygun = firsat[:len(olum)].T
        hedef = -olum.T.astype(float)
        sahte = hedef.copy()
        for j in sat:
            sahte[j, uygun[j]] = rng.permutation(hedef[j, uygun[j]])
        hedefler = np.concatenate((hedef, sahte, np.stack(kaynak)[:len(olum)].T))
        x = np.stack(girdiler)[:len(olum)].swapaxes(0, 1)
        w = egit(x, y[:len(olum), :, 2, 3].T, uygun, hedefler, rng)
        # Sabit tarama. Yalnız bir girdiyi değiştirerek öğrenilmiş kararı ölç.
        grid = np.array(np.meshgrid([3, 18], [3, 11], [.2, .8], indexing="ij"))
        probe = girdi(*grid.reshape(3, -1))
        q = ileri(np.broadcast_to(probe, (3*n, 8, 3)), w)[1]
        action = (q[:, :, 1] > q[:, :, 0]).reshape(3, n, 2, 2, 2)
        s[ad+"/duyar"] = np.stack([np.diff(action, axis=j).reshape(3, n, 4).any(2).T
                                   for j in (2, 3, 4)], -1)
        ilk = [a.copy() for a in w]+[risk.copy()]
        stok = np.full((n, len(AD)), 24)
        enerji = np.full_like(stok, 12)
        test = []
        for i in range(N, 2*N):
            r = risk[sat, :, z[i]]
            r[:, 8] = risk[sat, 8, 1-z[i]]
            git = (stok <= 12) & ((r <= .5) | (stok <= 4))
            xx = girdi(stok[:, 5:], enerji[:, 5:], r[:, 5:])
            # İki kaynak kopyası aynı ağı kullanır, sonuncusu ters işaret görür.
            xx = np.concatenate((xx[:, :1].repeat(2, 1), xx[:, 1:2].repeat(2, 1),
                                 xx[:, 2:]), 0)
            q = ileri(xx, w)[1]
            karar = q[:, :, 1] > q[:, :, 0]
            git[:, 5:7] = karar[:2*n, 0].reshape(2, n).T
            git[:, 7:] = karar[2*n:]
            git = (git | merak[i, :, None]) & firsat[i, :, None]
            stok, enerji, v = beden(stok, enerji, git, saldiri[i], delta[:, i])
            test.append(v)
        assert all(np.array_equal(a, b) for a, b in zip(ilk, w+[risk]))
        s[ad+"/A"] = np.stack(test).sum(0)
        assert np.array_equal(s[ad+"/A"][:, :, 0], s[ad+"/A"][:, :, 1:3].sum(2))
    return s


def rapor(s):
    print(AD, "ölüm, enerji, açlık, yaklaşma, yemek, saldırı")
    for ad in k.DUNYA:
        x = s[ad+"/A"]
        print(ad, "B aç/tok/rastgele", s[ad+"/B"].sum(0).tolist())
        print(ad, "eşit sayılar", s[ad+"/eşit"].sum((0, 2)).tolist())
        print(ad, "A", x.sum(0).tolist())
        print(ad, "stok/enerji/risk değişince karar değiştiren (ölüm, karışık, kaynak)",
              s[ad+"/duyar"].sum(0).tolist())
        for i, j in ((0, 1), (2, 3), (5, 4), (5, 6), (7, 4), (7, 8)):
            fark = x[:, i, 0]-x[:, j, 0]
            print(ad, AD[i], AD[j], "az/eşit/fazla", (fark < 0).sum(),
                  (fark == 0).sum(), (fark > 0).sum())


def kos(grup):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(28, 34), default=[31])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("28–30 veya 31–33 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    print("Gruplar", gs)
    rapor({a: np.concatenate([v[a] for v in veriler]) for a in veriler[0]})
