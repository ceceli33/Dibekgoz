"""004W · Fırsat sıklığı, stok uyarıları ve sabit stok kontrolü."""
import argparse
import numpy as np
from DIBEKGOZ_004S import k, n, N, KOSUL, ortamlar, r

ESIK = (r.p.SECILEN, .50, .75, .90)
KOL = ("kapalı", "açık", "004N")+ESIK+("iki neden", "açlık", "enerji", "ters",
    "stok", "darbe", "stok+darbe", "stok+darbe+004U",
    "14", "6", "seyrek14", "seyrek6", "seyrek14+6")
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
        fark[:, 4:8] = darbe[:, :4]*[0, 1, 1, 1]-az[:, :4]*[1, 0, 1, 1]
        # 004V stok+darbe ile aynı darbe kuralı. Oran t öncesine aittir.
        sec = (stok[:, 15:] == [14, 6, 14, 6, -1])
        sec[:, -1] = True
        sec[:, 2:] &= oran[:, None] < .5
        fark[:, 8:] = darbe[:, 4:].astype(int)-(az[:, 4:] & sec)
        assert (fark[:, 8:][~sag[:, 4:]] == 0).all()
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


def tok_test(delta, merak, f, sal):
    # Her adımda stok 24. Temel ve erken yaklaşma kapalı kalır.
    b = len(delta)
    stok = np.full((b, 2), 24)
    enerji = np.full_like(stok, 12)
    toplam = np.zeros((b, 2, 6), int)
    for t in range(N, 2*N):
        baz, erken = r.kararlar(stok, enerji, np.zeros_like(enerji))
        assert not (baz | erken).any()
        git = np.column_stack((merak[t] & f[t], np.zeros(b, bool)))
        stok, enerji, y = r.l.beden(stok, enerji, git, sal[t], delta[:, t])
        stok.fill(24)
        toplam += y
    assert not toplam[:, :, 2].any() and not toplam[:, 1, 3:].any()
    return toplam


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
            s[f"tok/{ad}/{j}"] = tok_test(delta, merak, *dunya[j])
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
    def al(tip):
        return np.array([[np.concatenate([s[f"{tip}/{ad}/{j}"+("/v" if tip != "tok" else "")]
                                           for s in veriler]) for ad in k.DUNYA] for j in KOSUL])
    tok = al("tok").sum((0, 1))
    idx = np.random.default_rng(40072).integers(len(tok), size=(10000, len(tok)))

    def kiyas(a, i, j):
        fark = a[:, i]-a[:, j]
        print(round(float(fark.sum()), 2),
              np.percentile(fark[idx].sum(1), [2.5, 97.5]).round(2))

    print("Sabit stok, merak açık/kapalı", tok.sum(0))
    kiyas(tok[..., 0], 0, 1)
    for tip in ("yerel", "ortak"):
        v = al(tip)
        print(tip, "ölüm, enerji, açlık, kıt açlık, bol ölüm, bol erken izin, ilk yaşam")
        tablo = np.column_stack((v[..., :3].sum((0, 1, 2)), v[:2, ..., 2].sum((0, 1, 2)),
            v[2:, ..., 0].sum((0, 1, 2)), v[2:, ..., 7].sum((0, 1, 2)),
            v[..., 8].mean((0, 1, 2))))
        for i in (2, 7, 12, 13, 14, 15, 16, 17, 18, 19):
            print(KOL[i], *tablo[i, :-1].astype(int), round(tablo[i, -1], 3))
        for i, j in ((17, 15), (18, 16), (19, 13), (19, 2), (19, 7)):
            print(KOL[i], "eksi", KOL[j], "ölüm / kıt açlık / bol ölüm")
            for a in (v[..., 0], v[:2, ..., 2], v[2:, ..., 0]):
                kiyas(a.sum((0, 1)), i, j)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(70, 71, 72), default=[70, 71, 72])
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
            np.savez_compressed(f"004W_{grup}.npz", **s)
        veriler.append(s)
    rapor(veriler)
