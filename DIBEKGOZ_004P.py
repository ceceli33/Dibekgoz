"""004P · Dört adımlık fırsat tahmini ve erken yaklaşma eşiği."""
import argparse
import numpy as np
import DIBEKGOZ_004O as o

k, l, N = o.k, o.l, o.N
ADAY = (o.ESIK, 1/32, .10, .125, .15, .20, .25, .30, .35, .40, .45)
SECILEN = .10
TABAN = ("kapalı", "açık", "004N", "sıklıksız")
TAHMIN = ("sıklıksız", "sıklıklı", "oran formülü")


def olasilik(w, x):
    return k.j.h.f.r.lojit(l.ileri(x, w)[1]).mean(-1)


def dene(akim, arka, grup):
    esik = np.array(ADAY if grup <= 48 else (o.ESIK, SECILEN), float)
    assert np.isfinite(esik).all()
    (z, f, _, sal, merak), fs, _ = o.n.gida(grup)
    b = len(akim[0])
    sat = np.arange(b)
    rng = np.random.default_rng(7700000+grup)
    rng.integers(2, size=b)
    rng.integers(2, size=(2*N, b))
    u = rng.random((2*N, b))
    assert np.array_equal(u < 1/3, f)
    bol = (np.arange(N)[:, None]//128+sat[None, :]) % 2 == 1
    fB = u[:N] < np.where(bol, 2/3, 1/6)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    goz = np.concatenate((fs[:256][:, :, [1, 7, 1, 7]], fs[256:][:, :, [7, 1, 1, 7]]))
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]
        w, risk, bas, s[ad+"/B"], _ = o.gecmis(delta, z, fB, sal, merak, grup)
        once = [a.copy() for a in w+[risk]]
        kor, ag = ([a[:, j] for a in w] for j in (0, 1))
        stok = np.full((b, 4, 4+len(esik)), 24)
        enerji = np.full_like(stok, 12)
        oran = np.tile(bas[:, None], (1, 4))
        y, tahmin, uygun, tarama = [], [], [], []
        for i, olay in enumerate(goz):
            t = N+i
            r = np.broadcast_to(risk[sat, z[t], None, None], stok.shape)
            git, erken = o.kararlar(stok, enerji, r)
            ilk = l.girdi(stok, enerji, r)
            x = np.concatenate((ilk, np.broadcast_to((2*oran-1)[:, :, None, None],
                                                      ilk.shape[:-1]+(1,))), -1)
            # Tahmin kalitesi her iki ağ için aynı 004N bedeninde ölçülür.
            xx = x[:, :, 2:4].copy()
            xx[..., 3] = 0
            p0 = olasilik(kor, xx.reshape(b, -1, 4)).reshape(b, 4, 2)
            probe = x[:, :, 2:3].copy()
            probe[..., :3] = l.girdi(15., 10., .2)
            xa = np.concatenate((x[:, :, 2:3], probe, x[:, :, 4:]), 2)
            p = olasilik(ag, xa.reshape(b, -1, 4)).reshape(b, 4, -1)
            tahmin.append(np.stack((p0[:, :, 0], p[:, :, 0], (1-oran)**4), -1))
            uygun.append(erken[:, :, 2] & olay & ~merak[t, :, None])
            izin = np.zeros_like(git)
            izin[:, :, 1] = True
            izin[:, :, 2] = oran < .5
            izin[:, :, 3] = p0[:, :, 1] > o.ESIK
            izin[:, :, 4:] = p[:, :, 2:] > esik
            tarama.append(np.concatenate(((oran < .5)[..., None], p[:, :, 1:2] > esik), 2))
            ek = erken & izin & ~merak[t, :, None, None] & olay[..., None]
            git = (git | ek | merak[t, :, None, None]) & olay[..., None]
            def duz(a):
                return a.reshape(b, -1)
            stok, enerji, v = l.beden(duz(stok), duz(enerji), duz(git), sal[t], delta[:, t])
            stok, enerji = stok.reshape(git.shape), enerji.reshape(git.shape)
            y.append(np.concatenate((v.reshape(git.shape+(6,)), ek[..., None]), 3))
            oran += (olay-oran)/32
        assert all(np.array_equal(a, c) for a, c in zip(once, w+[risk]))
        y, p, q = np.stack(y), np.stack(tahmin), np.stack(tarama)
        assert np.array_equal(y[:256, :, :2], y[:256, :, 2:])
        assert np.array_equal(q[:257, :, :2], q[:257, :, 2:])
        s[ad+"/A"] = np.stack([a.sum(0) for a in (y[:256], y[256:320], y[-64:], y[256:])], 2)
        hedef = np.array([False, True])[None, :, None]
        seri = np.lib.stride_tricks.sliding_window_view(q[256:, :, :2] == hedef, 16, axis=0).all(-1)
        s[ad+"/geç"] = np.where(seri.any(0), seri.argmax(0)+1, 0)
        s[ad+"/eski"] = q[255, :, :2] != hedef
        # Gelecek ve gerçek ortam yalnız puanlayıcıya gider.
        yok = ~np.lib.stride_tricks.sliding_window_view(goz[1:], 4, axis=0).any(-1)
        assert not np.any(yok & goz[1:-3])
        hata = (p[:-4]-yok[..., None])**2
        s[ad+"/brier"] = hata.mean(0)
        mask = np.stack(uygun)
        s[ad+"/karar"] = np.concatenate(((hata*mask[:-4, ..., None]).sum(0),
                                        mask[:-4].sum(0)[..., None]), -1)
        bolA = np.concatenate((np.tile([False, True, False, True], (256, 1)),
                               np.tile([True, False, False, True], (256, 1))))[:, None, :]
        for isim, sec in (("bol", bolA), ("kıt", ~bolA)):
            bak = mask & sec
            ret = p[..., 1, None] > esik
            yanlis = ret if isim == "bol" else ~ret
            s[ad+"/"+isim] = np.concatenate((bak.sum(0)[..., None],
                (yanlis & bak[..., None]).sum(0)), -1)
            # Ortamı kesen dört pencereyi yalnız koşula özgü ortalamadan çıkar.
            sabit = np.broadcast_to(sec[:-4], yok.shape).copy()
            sabit[252:256] = False
            s[ad+"/"+isim+"_kal"] = np.concatenate((sabit.sum((0, 2))[:, None],
                (sabit*yok).sum((0, 2))[:, None], (p[:-4]*sabit[..., None]).sum((0, 2))), 1)
    return s


def rapor(s, gruplar):
    on = gruplar[0] <= 48
    esik = ADAY if on else (o.ESIK, SECILEN)
    print("Gruplar", gruplar, "kollar", TABAN+esik)
    def birles(key):
        return np.stack([s[ad+"/"+key] for ad in k.DUNYA])
    a = birles("A")
    toplam = a[:, :, :, 0]+a[:, :, :, 3]
    olum = toplam[..., 0].sum((0, 1))
    print("512 ölüm", olum.sum(0).tolist(), "geçiş", olum[:2].sum(0).tolist(),
          "sabit", olum[2:].sum(0).tolist())
    if not on:
        # Aynı başlangıcın 12 koşulunu birlikte yeniden örnekle.
        rng = np.random.default_rng(40051)
        kayip = toplam[..., 0].sum((0, 2))
        idx = rng.integers(len(kayip), size=(10000, len(kayip)))
        for j in (2, 4):
            fark = kayip[:, 5]-kayip[:, j]
            print("0,10 eksi", (TABAN+esik)[j], "fark ve %95 bootstrap",
                  fark.sum(), np.percentile(fark[idx].sum(1), [2.5, 97.5]).tolist())
    if on and len(gruplar) == 3:
        eniyi = esik[np.argmin(olum.sum(0)[4:])]
        print("Ön panel seçimi", eniyi)
        assert eniyi == SECILEN
    print("Brier", TAHMIN, birles("brier").mean((0, 1, 2)).round(6).tolist())
    kar = birles("karar").sum((0, 1, 2))
    print("Karar anı Brier", (kar[:3]/kar[3]).round(6).tolist())
    for isim in ("bol", "kıt"):
        c = birles(isim+"_kal").sum((0, 1))
        print(isim, "gerçek ve üç tahmin", (c[1:]/c[0]).round(5).tolist())
        print(isim, "uygun olay ve eşiklere göre ters izin sayısı",
              birles(isim).sum((0, 1, 2)).tolist())
    for j, yol in enumerate(o.YOL):
        print(yol, "512 ölüm", olum[j].tolist())
        if j < 2:
            print(yol, "ilk 64 ölüm", a[:, :, j, 1, :, 0].sum((0, 1)).tolist())
            print(yol, "son 256 ölüm/enerji/açlık", a[:, :, j, 3].sum((0, 1))[:, :3].tolist())
    for ad in k.DUNYA:
        print(ad, "ortak B ölüm", s[ad+"/B"][:, 0].sum())
        for j, yol in enumerate(o.YOL[:2]):
            for i in (0, 1, len(esik)):
                eski = s[ad+"/eski"][:, j, i]
                t = s[ad+"/geç"][:, j, i]
                ok = t[eski & (t > 0)]
                print(ad, yol, (("004N",)+esik)[i],
                      "önce uygun/geçen/medyan", eski.sum(), len(ok),
                      np.median(ok) if len(ok) else "-")


def kos(grup):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(46, 52), default=[49])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("46–48 veya 49–51 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    rapor({a: np.concatenate([v[a] for v in veriler]) for a in veriler[0]}, gs)
