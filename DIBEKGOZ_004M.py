"""004M · Ölümden sonra sınırlı karar düzeltme ve koşullu ağ genişlemesi."""
import argparse
import numpy as np
import DIBEKGOZ_004L as l

k = l.k
N, IZ = 512, 24
AD = ("004K", "kural", "açlık8", "enerji8", "birlikte8", "birlikte16", "büyüyen", "ayrı8+8")
ESIK = .15


def gecmis(z, firsat, saldiri, merak, delta):
    # 004K'nın kendi davranışı. Her ağ aynı karar ve sonuçları görür.
    n = len(delta)
    sat = np.arange(n)
    say = np.full((n, 2), 2.)
    vur = np.ones((n, 2))
    stok = np.full((n, 1), 24)
    enerji = np.full_like(stok, 12)
    x, y = [], []
    for i in range(N):
        risk = vur[sat, z[i]]/say[sat, z[i]]
        x.append(l.girdi(stok[:, 0], enerji[:, 0], risk))
        git = ((stok[:, 0] <= 12) & ((risk <= .5) | (stok[:, 0] <= 4))) | merak[i]
        git &= firsat[i]
        stok, enerji, v = l.beden(stok, enerji, git[:, None], saldiri[i], delta[:, i])
        say[sat, z[i]] += git
        vur[sat, z[i]] += v[:, 0, 5]
        y.append(v[:, 0])
    return np.stack(x), np.stack(y), vur/say


def egit(x, y, firsat, grup):
    # Her satır ayrı birey. İlk 8 birim özdeş, çıkışlar başlangıçta sıfır.
    n = x.shape[1]
    rng = np.random.default_rng(9400000+grup)
    w = np.repeat(rng.normal(0, .65, (n, 1, 4, 16)), 5, axis=1)
    v = np.zeros((n, 5, 16))
    boy = np.full((n, 5), 8)
    boy[:, 3] = 16
    son = np.zeros(n, int)
    ilk = np.zeros(n, int)
    guncel = np.zeros((n, 2), int)
    # Sırayla yalnız son ölümden sonraki ve son 24 adımdaki kararlar.
    for i, sat in zip(*np.where(y[:, :, 0])):
        aclik = y[i, sat, 2]
        if aclik and ilk[sat] == 0:
            ilk[sat] = i+1
            assert np.array_equal(v[sat, 2], v[sat, 4])
            assert np.array_equal(w[sat, 2], w[sat, 4])
            assert not v[sat, 4, 8:].any()
            boy[sat, 4] = 16
        a = np.arange(max(son[sat], i-IZ+1), i+1)
        son[sat] = i+1
        # Açlıkta kaçırılan fırsatlar, enerji kaybında gerçekten saldırı
        # yaşanan yaklaşmalar. Görülmeyen alternatif sonuçlar kullanılmaz.
        sec = (firsat[a, sat] & ~y[a, sat, 3]) if aclik else y[a, sat, 5]
        a = a[sec]
        if not len(a):
            continue
        guncel[sat, int(aclik)] += 1
        xx = np.column_stack((x[a, sat], np.ones(len(a))))
        agirlik = .93**(i-a)
        agirlik /= agirlik.sum()
        h = np.tanh(xx @ w[sat])
        skor = (h*v[sat, :, None, :]).sum(2)
        hata = ((1 if aclik else -1)-skor)*agirlik
        hata[int(aclik)] = 0  # Açlıksa enerji kolu, enerjiyse açlık kolu kapalı.
        aktif = np.arange(16)[None, :] < boy[sat, :, None]
        dv = (h*hata[:, :, None]).sum(1)*aktif
        dh = (1-h*h)*v[sat, :, None, :]*hata[:, :, None]
        w[sat] += .08*(xx.T @ dh)
        v[sat] += (.65/boy[sat, :, None])*dv
    assert np.array_equal(boy[:, 4] == 16, y[:, :, 2].any(0))
    assert np.isfinite(w).all() and np.isfinite(v).all()
    return w, v, ilk, guncel


def dene(akim, arka, grup):
    z, firsat, _, saldiri, merak = k.besin(grup)
    n = len(akim[0])
    sat = np.arange(n)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        x, y, risk = gecmis(z, firsat, saldiri, merak, delta)
        w, v, ilk, guncel = egit(x, y, firsat, grup)
        s[ad+"/B"], s[ad+"/ilk"], s[ad+"/güncelleme"] = y.sum(0), ilk, guncel
        once = [a.copy() for a in (risk, w, v)]
        stok = np.full((n, len(AD)), 24)
        enerji = np.full_like(stok, 12)
        test = []
        for i in range(N, 2*N):
            r = np.broadcast_to(risk[sat, z[i], None], stok.shape)
            temel = (stok <= 12) & ((r <= .5) | (stok <= 4))
            # Yalnız bu iki çatışmada müdahale. Son stokta beklemeye zorlama.
            erken = (stok > 12) & (stok <= 18) & (enerji >= 8) & (r <= .5)
            vazgec = (stok >= 2) & (stok <= 4) & (enerji <= 6) & (r > .5)
            xx = l.girdi(stok[:, 2:7], enerji[:, 2:7], r[:, 2:7])
            h = np.tanh(np.einsum("nki,nkij->nkj", xx, w[:, :, :3])+w[:, :, 3])
            puan = (h*v).sum(2)
            git = temel.copy()
            git[:, 1] = (temel[:, 1] | erken[:, 1]) & ~vazgec[:, 1]
            git[:, 2:7] |= erken[:, 2:7] & (puan > ESIK)
            git[:, 2:7] &= ~(vazgec[:, 2:7] & (puan < -ESIK))
            # Ek kol: aynı 16 birim bütçesini iki bağımsız sekizli olarak kullan.
            # Kendi beden durumunu iki uzman ağa ver. Başka kolun kararı alınmaz.
            xs = l.girdi(stok[:, 7], enerji[:, 7], r[:, 7])
            hs = np.tanh(np.einsum("ni,nkij->nkj", xs, w[:, :2, :3])+w[:, :2, 3])
            ps = (hs*v[:, :2]).sum(2)
            git[:, 7] |= erken[:, 7] & (ps[:, 0] > ESIK)
            git[:, 7] &= ~(vazgec[:, 7] & (ps[:, 1] < -ESIK))
            git = (git | merak[i, :, None]) & firsat[i, :, None]
            baz = (temel | merak[i, :, None]) & firsat[i, :, None]
            assert not ((git != baz) & ~(erken | vazgec)).any()
            stok, enerji, sonuc = l.beden(stok, enerji, git, saldiri[i], delta[:, i])
            test.append(np.concatenate((sonuc, (git & ~baz)[:, :, None],
                                        (baz & ~git)[:, :, None]), 2))
        assert all(np.array_equal(a, b) for a, b in zip(once, (risk, w, v)))
        t = np.stack(test).sum(0)
        assert np.array_equal(t[:, :, 0], t[:, :, 1]+t[:, :, 2])
        assert np.array_equal(t[ilk == 0, 4], t[ilk == 0, 6])
        s[ad+"/A"] = t
    return s


def rapor(s):
    print(AD, "ölüm, enerji, açlık, yaklaşma, yemek, saldırı, erken git, vazgeç")
    for ad in k.DUNYA:
        b, a, ilk = (s[ad+"/"+x] for x in ("B", "A", "ilk"))
        print(ad, "B", b.sum(0).tolist(), "büyüyen", (ilk > 0).sum(),
              "ilk açlık medyanı", np.median(ilk[ilk > 0]) if ilk.any() else "-")
        print(ad, "enerji/açlık güncellemesi", s[ad+"/güncelleme"].sum(0).tolist())
        print(ad, "A", a.sum(0).tolist())
        print(ad, "B+A ölüm", (a[:, :, 0]+b[:, 0, None]).sum(0).tolist())
        for i, j in ((1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (5, 4),
                     (6, 0), (6, 1), (6, 4), (6, 5), (7, 0), (7, 1), (7, 5), (7, 2)):
            f = a[:, i, 0]-a[:, j, 0]
            print(ad, AD[i], AD[j], "az/eşit/fazla", (f < 0).sum(),
                  (f == 0).sum(), (f > 0).sum())


def kos(grup):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(31, 40), default=[34])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("31–33, 34–36 veya 37–39 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    print("Gruplar", gs)
    rapor({a: np.concatenate([v[a] for v in veriler]) for a in veriler[0]})
