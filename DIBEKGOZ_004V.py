"""004V · Ölüm öncesi stok ve darbe sinyalleri."""
import argparse
import numpy as np
from DIBEKGOZ_004S import k, n, N, KOSUL, ortamlar, r

ESIK = (r.p.SECILEN, .50, .75, .90)
KOL = ("kapalı", "açık", "004N")+ESIK+("iki neden", "açlık", "enerji", "ters",
    "stok", "darbe", "stok+darbe", "stok+darbe+004U")
assert ESIK[0] == .10


def test(delta, z, merak, f, sal, egitim):
    agirlik, risk, bas, son, _ = egitim
    w = [a[:, 2] for a in agirlik]  # 004R yemek-tümü
    oran, ara = bas.copy(), son.copy()
    b = len(risk)
    stok = np.full((b, len(KOL)), 24)
    enerji = np.full_like(stok, 12)
    sonuc, kayit, iz = [], [], []
    # Yüzde puanı olarak eşik. Aynı başlangıç, her kolun kendi deneyimi.
    esik = np.full((b, len(KOL)-7), 75)
    yon = np.array([1, 0, 1, -1])
    ac = np.array([1, 1, 0, -1])
    for t in range(N, 2*N):
        tehlike = np.broadcast_to(risk[np.arange(b), z[t], None], stok.shape)
        baz, erken = r.kararlar(stok, enerji, tehlike)
        # Sıklık ve zaman dış olaylardan, stok ve enerji kendi kararlarından gelir.
        x = np.concatenate((r.l.girdi(stok[:, 3:], enerji[:, 3:], tehlike[:, 3:]),
                            np.broadcast_to(np.stack((2*oran-1, r.zaman(ara)), -1)[:, None],
                                            (b, len(KOL)-3, 2))), -1)
        p = r.p.olasilik(w, x)
        assert np.isfinite(p).all()
        iz.append(esik.copy())
        izin = np.column_stack((np.zeros(b, bool), np.ones(b, bool), oran < .5, p[:, :4] > ESIK, p[:, 4:] > esik/100))
        uygun = erken & f[t, :, None] & ~merak[t, :, None]
        git = (baz | (erken & izin) | merak[t, :, None]) & f[t, :, None]
        assert np.array_equal(git & uygun, izin & uygun)
        # Her uygun anda ağın çıktısı. Diğer adımlar -1.
        kayit.append(np.where(uygun[:, 3:], p, -1.))
        onceki = stok[:, 11:].copy()
        stok, enerji, y = r.l.beden(stok, enerji, git, sal[t], delta[:, t])
        # Karardan sonra, yalnız kendi bedeninde gözlenen sonuca göre.
        fark = np.zeros_like(esik)
        fark[:, :4] = y[:, 7:11, 1]*yon-y[:, 7:11, 2]*ac
        # Yalnız hayatta kalınan adımlarda her aşağı geçiş bir uyarıdır.
        sag = ~y[:, 11:, 0]
        az = sag & (stok[:, 11:] < onceki) & np.isin(stok[:, 11:], [14, 6])
        darbe = sag & y[:, 11:, 5]
        fark[:, 4:] = darbe*[0, 1, 1, 1]-az*[1, 0, 1, 1]
        fark[:, 7] += y[:, 14, 1].astype(int)-y[:, 14, 2]
        assert not (fark[:, 4:7][~sag[:, :3]] != 0).any()
        esik = np.clip(esik+10*fark, 10, 95)
        sonuc.append(np.concatenate((y, uygun[..., None], (izin & uygun)[..., None]), -1))
        ara = np.where(f[t], 0, ara+1)
        oran += (f[t]-oran)/32
    y, log = np.stack(sonuc), np.stack(kayit, 1)
    v = y.sum(0)
    assert (v[..., 0] == v[..., 1]+v[..., 2]).all()
    iz = np.stack(iz, 1)
    assert np.array_equal((log[:, :, :4] > ESIK).sum(1), v[:, 3:7, 7])
    assert np.array_equal((log[:, :, 4:] > iz/100).sum(1), v[:, 7:, 7])
    assert (iz[:, 0] == 75).all()
    # Gerçek kararın sabit 0,75 kolundan ilk ayrıldığı adım.
    ayrim = y[:, :, 7:, 3] != y[:, :, 5:6, 3]
    ilk_fark = np.where(ayrim.any(0), ayrim.argmax(0)+1, 0)
    assert (ilk_fark != 1).all()
    for i in range(3, len(KOL)):
        for j, say in ((0, 0), (1, v[:, i, 6])):
            ayni = v[:, i, 7] == say
            assert np.array_equal(y[:, ayni, j], y[:, ayni, i])
    ilk = np.where(y[..., 0].any(0), y[..., 0].argmax(0)+1, N)
    assert np.array_equal(ilk[:, 5], ilk[:, 7])
    assert np.array_equal(ilk[:, 13], ilk[:, 14])
    return np.concatenate((v, ilk[..., None]), -1), log, iz, ilk_fark, y[-128:, :, :, 6:8].sum(0)


def dene(akim, arka, grup):
    z, merak, dunya = ortamlar(grup)
    su = akim[2][:, k.j.g.BAS:k.j.g.BAS+2*N]
    s = {}
    for ad in k.DUNYA:
        d = np.concatenate([arka[ad+"/"+son+"_akis"] for son in ("B", "A")], 1)
        delta = np.where(su, 1, -2)-(d[:, :, 2] | d[:, :, 3])-6*d[:, :, 1]

        def egit(j):
            f, sal = dunya[j]
            return r.gecmis(delta, z, f[:N], sal, merak, grup)

        ortak = egit(4)
        for j in KOSUL:
            for tip, egitim in (("yerel", egit(j)), ("ortak", ortak)):
                key = f"{tip}/{ad}/{j}/"
                once = [a.copy() for a in egitim[0]+list(egitim[1:])]
                veri = test(delta, z, merak, *dunya[j], egitim)
                for alan, a in zip(("v", "log", "esik", "ayrim", "son"), veri):
                    s[key+alan] = a
                assert all(np.array_equal(x, y) for x, y in zip(once, egitim[0]+list(egitim[1:])))
    return s


def rapor(veriler):
    print(KOL)
    for tip in ("yerel", "ortak"):
        def al(alan):
            return np.array([[np.concatenate([s[f"{tip}/{ad}/{j}/{alan}"] for s in veriler])
                              for ad in k.DUNYA] for j in KOSUL])
        v, ayrim = al("v"), al("ayrim")
        print(tip, "ölüm, enerji, açlık, yaklaşma, yemek, darbe, uygun, izin, ilk ölüm adımı toplamı")
        print(v.sum((0, 1, 2)))
        ilk = v[..., 8]
        print("ilk yaşam ort.", ilk.mean((0, 1, 2)).round(3))
        print("kıt açlık", v[:2, ..., 2].sum((0, 1, 2)))
        print("ilk ölümden kesin önce farklı karar",
              ((ayrim > 0) & (ayrim < ilk[..., 7:]) & (ayrim < ilk[..., 5:6])).sum((0, 1, 2)))
        for j, a in zip(KOSUL, v):
            print(n.KOSUL[j], "ölüm", a[..., 0].sum((0, 1)),
                  "ilk yaşam", a[..., 8].mean((0, 1)).round(2))
        idx = np.random.default_rng(40069).integers(v.shape[2], size=(10000, v.shape[2]))
        for i, j in ((13, 7), (13, 2), (14, 7), (11, 7), (12, 7)):
            print(KOL[i], "eksi", KOL[j])
            for ad, a in (("ölüm", v[..., 0].sum((0, 1))),
                          ("ilk yaşam", ilk.mean((0, 1))),
                          ("kıt açlık", v[:2, ..., 2].sum((0, 1)))):
                fark = a[:, i]-a[:, j]
                islem = np.mean if ad == "ilk yaşam" else np.sum
                print(ad, round(float(islem(fark)), 3),
                      np.percentile(islem(fark[idx], axis=1), [2.5, 97.5]).round(3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(67, 68, 69), default=[67, 68, 69])
    parser.add_argument("--kaydet", action="store_true", help="Adım kayıtlarını NPZ olarak sakla")
    args = parser.parse_args()
    if len(set(args.grup)) != len(args.grup):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in args.grup:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        s = dene(akim, arka, grup)
        if args.kaydet:
            np.savez_compressed(f"004V_{grup}.npz", **s)
        veriler.append(s)
    rapor(veriler)
