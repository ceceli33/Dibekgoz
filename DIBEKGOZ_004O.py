"""004O · Kıtlık ve bolluk geçişinde gözlenen sıklıkla erken yaklaşma."""
import argparse
import numpy as np
import DIBEKGOZ_004N as n

k, l, N = n.k, n.m.l, n.N
AD = ("erken kapalı", "erken açık", "004N", "fırsat kör", "fırsat sıklık",
      "ölüm kör", "ölüm sıklık")
YOL = ("kıt→bol", "bol→kıt", "kıt→kıt", "bol→bol")
ESIK = 1/16


def kararlar(stok, enerji, r):
    temel = (stok <= 12) & ((r <= .5) | (stok <= 4))
    erken = (stok > 12) & (stok <= 18) & (enerji >= 8) & (r <= .5)
    vazgec = (stok >= 2) & (stok <= 4) & (enerji <= 6) & (r > .5)
    return temel & ~vazgec, erken


def egit(x, hedef, maske, grup):
    # Ağ başına 4-8-2, 58 parametre. Aynı ilk değerler, bireyler arası paylaşım yok.
    b = x.shape[0]
    rng = np.random.default_rng(9500000+grup)
    w = [rng.normal(0, .45, (b, 1, 4, 8)), np.zeros((b, 1, 1, 8)),
         rng.normal(0, .08, (b, 1, 8, 2)), np.zeros((b, 1, 1, 2))]
    w = [np.repeat(a, 4, axis=1) for a in w]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    x = np.repeat(x[:, None], 4, 1)
    x[:, ::2, :, 3] = 0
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
    xx, yy, deneme = [], [], []
    for i in range(N):
        r = vur[sat, z[i]]/say[sat, z[i]]
        xx.append(np.column_stack((l.girdi(stok, enerji, r), 2*oran-1)))
        baz, erken = kararlar(stok, enerji, r)
        deneme.append(erken & f[i] & ~merak[i])
        git = (baz | (erken & (rng.random(b) < .5)) | merak[i]) & f[i]
        stok, enerji, y = l.beden(stok[:, None], enerji[:, None], git[:, None],
                                  sal[i], delta[:, i])
        stok, enerji, y = stok[:, 0], enerji[:, 0], y[:, 0]
        yy.append(y)
        say[sat, z[i]] += git
        vur[sat, z[i]] += y[:, 5]
        oran += (f[i]-oran)/32
    y = np.stack(yy)
    # Fırsat hedefi yalnız geçmişte sonlanmış dört adım, ölüm hedefi ise
    # kararla başlayan 12 adım. A bölümünden eğitim örneği alınmaz.
    pencere = np.lib.stride_tricks.sliding_window_view
    yok = ~pencere(f[1:], 4, axis=0).any(-1)
    kayip = pencere(y[:, :, 0], 12, axis=0).any(-1)
    hedef = np.zeros((b, 4, N, 2))
    maske = np.zeros_like(hedef)
    hedef[:, :2, :N-4] = yok.T[:, None, :, None]
    maske[:, :2, :N-4] = 1
    hedef[:, 2:, :N-11] = kayip.T[:, None, :, None]
    sec = np.stack((~y[:, :, 3], y[:, :, 3]), -1) & np.stack(deneme)[:, :, None]
    maske[:, 2:, :N-11] = sec[:N-11].swapaxes(0, 1)[:, None]
    w = egit(np.stack(xx, 1), hedef, maske, grup)
    return w, vur/say, oran, y.sum(0), sec[:N-11].sum(0)


def izin(w, x):
    x[:, ::2, :, 3] = 0
    q = l.ileri(x, w)[1]
    p = k.j.h.f.r.lojit(q)
    # İki fırsat çıkışı aynı olayı tahmin eder. Ortalama alınır.
    return np.concatenate((p[:, :2].mean(-1) > ESIK,
                           p[:, 2:, :, 1] < p[:, 2:, :, 0]), 1).swapaxes(1, 2)


def dene(akim, arka, grup):
    (z, f, _, sal, merak), fs, _ = n.gida(grup)
    b = len(akim[0])
    sat = np.arange(b)
    # B'de dört 128'lik dönem. Başlangıç yönü dengeli. A'da aynı rastgele
    # sayıların iki eşiği, aynı saldırı ve keşif dizisi kullanılır.
    rng = np.random.default_rng(7700000+grup)
    rng.integers(2, size=b)
    rng.integers(2, size=(2*N, b))
    u = rng.random((2*N, b))
    assert np.array_equal(u < 1/3, f)
    bol = (np.arange(N)[:, None]//128+sat[None, :]) % 2 == 1
    fB = u[:N] < np.where(bol, 2/3, 1/6)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        w, risk, bas, s[ad+"/B"], s[ad+"/örnek"] = gecmis(delta, z, fB, sal, merak, grup)
        once = [a.copy() for a in w+[risk]]
        stok = np.full((b, 4, len(AD)), 24)
        enerji = np.full_like(stok, 12)
        oran = np.tile(bas[:, None], (1, 4))
        y, tarama = [], []
        for i in range(N):
            t = N+i
            o = fs[i][:, [1, 7, 1, 7] if i < 256 else [7, 1, 1, 7]]
            r = np.broadcast_to(risk[sat, z[t], None, None], stok.shape)
            git, erken = kararlar(stok, enerji, r)
            x = l.girdi(stok[:, :, 3:], enerji[:, :, 3:], r[:, :, 3:])
            x = np.concatenate((x, np.broadcast_to((2*oran-1)[:, :, None, None],
                                                   x.shape[:-1]+(1,))), -1).swapaxes(1, 2)
            # Aynı stok 15, enerji 10, tahmini risk 0,2 ile politikayı salt oku.
            probe = x.copy()
            probe[..., :3] = l.girdi(15., 10., .2)
            karar = izin(w, np.concatenate((x, probe), 2))
            gate = np.concatenate((np.zeros_like(oran[:, :, None], bool),
                                   np.ones_like(oran[:, :, None], bool),
                                   (oran < .5)[:, :, None], karar[:, :4]), 2)
            tarama.append(np.concatenate((gate[:, :, :3], karar[:, 4:]), 2))
            ek = erken & gate & ~merak[t, :, None, None] & o[:, :, None]
            git = (git | ek | merak[t, :, None, None]) & o[:, :, None]
            def duz(a):
                return a.reshape(b, -1)
            stok, enerji, v = l.beden(duz(stok), duz(enerji), duz(git), sal[t], delta[:, t])
            stok, enerji = stok.reshape(git.shape), enerji.reshape(git.shape)
            y.append(np.concatenate((v.reshape(git.shape+(6,)), ek[..., None]), 3))
            oran += (o-oran)/32
        assert all(np.array_equal(a, c) for a, c in zip(once, w+[risk]))
        y, p = np.stack(y), np.stack(tarama)
        assert np.array_equal(y[:256, :, :2], y[:256, :, 2:])
        assert np.array_equal(p[:257, :, :2], p[:257, :, 2:])
        assert (p[:, :, :, 3] == p[0, :, :, 3]).all()
        assert (p[:, :, :, 5] == p[0, :, :, 5]).all()
        s[ad+"/A"] = np.stack([a.sum(0) for a in (y[:256], y[256:320], y[-64:], y[256:])], 2)
        # Yeni duruma uygun ilk 16 ardışık kararın başlangıcı, 1 tabanlı.
        hedef = np.array([False, True])[None, :, None]
        dogru = p[256:, :, :2] == hedef
        seri = np.lib.stride_tricks.sliding_window_view(dogru, 16, axis=0).all(-1)
        gec = np.where(seri.any(0), seri.argmax(0)+1, 0)
        s[ad+"/geç"] = gec
        s[ad+"/eski"] = p[255, :, :2] != hedef
    return s


def rapor(s):
    print(AD, "ölüm, enerji, açlık, yaklaşma, yemek, saldırı, erken git")
    for ad in k.DUNYA:
        print(ad, "ortak B", s[ad+"/B"].sum(0).tolist(),
              "bekle/git örnekleri", s[ad+"/örnek"].sum(0).tolist())
        for j, yol in enumerate(YOL):
            a = s[ad+"/A"][:, j]
            for i, bolum in enumerate(("önce", "ilk64", "son64", "sonra")):
                print(ad, yol, bolum, a[:, i].sum(0).tolist())
            toplam = a[:, 0, :, 0]+a[:, 3, :, 0]
            print(yol, "A ölüm", toplam.sum(0).tolist(),
                  "B+A", (toplam.sum(0)+s[ad+"/B"][:, 0].sum()).tolist())
            for x, y in ((4, 3), (6, 5), (4, 2), (6, 2)):
                fark = a[:, 3, x, 0]-a[:, 3, y, 0]
                print(yol, AD[x], AD[y], "sonra az/eşit/fazla",
                      (fark < 0).sum(), (fark == 0).sum(), (fark > 0).sum())
            if j < 2:
                for i in (2, 3, 4, 5, 6):
                    eski = s[ad+"/eski"][:, j, i]
                    t = s[ad+"/geç"][:, j, i]
                    ok = t[eski & (t > 0)]
                    print(yol, AD[i], "önce uygun, geçiş yapan, medyan başlangıç",
                          eski.sum(), len(ok), np.median(ok) if len(ok) else "-")


def kos(grup):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(43, 49), default=[46])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("43–45 veya 46–48 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    print("Gruplar", gs)
    rapor({a: np.concatenate([v[a] for v in veriler]) for a in veriler[0]})
