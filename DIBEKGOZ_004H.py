"""004H · Erken kayıt ve korunma sırasında kaçan geri bildirim. CPU, NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004G as g

f, e = g.f, g.e
K = f.K
AD = ("güncel", "004F", "dış kayıt", "erken")


def adim(m, o, kes, su, t, mod, erken, isabet):
    z = f.r.Z[o]
    p = f.r.lojit(np.einsum("bi,bi->b", z, m["u"][:, K]))*m["g"][:, K]
    acik = (p <= 1/6) | kes
    # Boş erken kayıt için 004F'nin geç yazımını kapat. Doluysa seçici aynı.
    bos = erken & ~m["dolu"]
    v = f.adim(m, o, kes, su, t, np.where(bos, 0, mod))
    bak = bos & acik
    m["hata"][bak] += ((v[bak, 1]-p[bak])**2-m["hata"][bak])/128
    m["iyi"] += bak & v[:, 1] & (p > .5)
    yaz = bak & (m["iyi"] >= isabet) & (m["hata"] < .012) & (m["g"][:, K] > .8)
    m["iz"][yaz] = m["u"][yaz, K]
    m["dolu"][yaz] = True
    v[yaz, 4] = True
    return v, p, acik


def dene(akim, aralar=g.ARALAR, isabet=32):
    ev, kes, su, kur = akim
    n = len(ev)
    m = f.kur(4*n)
    m.update(hata=np.ones(4*n), iyi=np.zeros(4*n, int))
    mod = np.repeat([0, 3, 0, 3], n)
    erken = np.arange(4*n) >= 3*n
    sat = np.arange(n)
    zaman = np.zeros(n, int)
    cagri = np.zeros(n, int)
    sonuc = {}
    for i in range(g.BAS+max(aralar)):
        o = ev[:, i]
        t = kur[0, sat, o] if i < g.BAS else np.zeros(n, bool)
        x = [np.tile(j, 4) for j in (o, kes[:, i], su[:, i], t)]
        v, _, _ = adim(m, *x, mod, erken, isabet)
        zaman[v[erken, 4]] = i+1
        cagri += v[erken, 5]
        ara = i+1-g.BAS
        if ara in aralar:
            s = dict(zaman=zaman.copy(), cagri=cagri.copy(),
                     once=m["dolu"].reshape(4, n).T.copy())
            dallan(akim, e.kopya(m), ara, s, erken, isabet)
            sonuc[ara] = s
    return sonuc


def tani(iz, z, p, acik, t, puan, tepe, say, aktif):
    # Yalnız değerlendirici. Aynı karar dizisi üzerinde açık ve tüm sonuçları
    # karşılaştır. İlk gerçek çağrıdan sonra o satır için ölçümü durdur.
    eski = f.r.lojit(np.einsum("bi,bi->b", z, iz))
    def log(q):
        return np.log(np.clip(np.where(t, q, 1-q), .02, .98))
    fark = log(eski)-log(p)
    ayrik = (eski > 1/6) != (p > 1/6)
    say += np.column_stack((acik, ayrik, ayrik & acik, ~acik & ~t,
                            abs(eski-p), np.ones(len(t))))*aktif[:, None]
    for j, izin in enumerate((aktif & acik, aktif)):
        puan[j, izin] = np.maximum(0, .95*puan[j, izin]+fark[izin])
    np.maximum(tepe, puan, out=tepe)


def dallan(akim, ilk, ara, s, erken, isabet):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    mod = np.repeat([0, 3, 3, 3], n)
    dis = slice(2*n, 3*n)
    ilk["iz"][dis] = ilk["u"][dis, K]
    ilk["dolu"][dis] = True
    assert not ilk["kanit"][dis].any()

    def oyna(m, bas, k, ad):
        y = []
        incele = bas == 512 and ad.startswith("ters/")
        if incele:
            puan = np.tile(m["kanit"][dis], (2, 1))
            tepe = puan.copy()
            say = np.zeros((n, 6))
            aktif = np.ones(n, bool)
        for j in range(bas, bas+512):
            i = e.c.N+j
            o = ev[:, i]
            t = k[sat, o]
            x = [np.tile(v, 4) for v in (o, kes[:, i], su[:, g.BAS+ara+j], t)]
            v, p, acik = adim(m, *x, mod, erken, isabet)
            y.append(v.reshape(4, n, 6))
            if incele:
                tani(m["iz"][dis], f.r.Z[o], p[dis], acik[dis], t,
                     puan, tepe, say, aktif)
                assert np.array_equal(aktif & (puan[0] >= 5), aktif & v[dis, 5])
                aktif &= ~v[dis, 5]
        if incele:
            s[ad+"_tepe"] = tepe.T
            s[ad+"_say"] = say
        y = np.stack(y).swapaxes(1, 2)
        assert (y[:, :, :, [1, 3]].sum((0, 3)) == 128).all()
        sec = y[:, :, :, 5]
        s[ad+"_ilk"] = np.where(sec.any(0), sec.argmax(0)+1, 0)
        s[ad] = np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)

    for ad, k in zip(e.DUNYA, kur):
        m = e.kopya(ilk)
        oyna(m, 0, k, ad+"/B")
        for son, hedef in (("A", kur[0]), ("B2", k)):
            oyna(e.kopya(m), 512, hedef, ad+"/"+son)
        x, y = s[ad+"/A"], s[ad+"/B2"]
        assert np.array_equal(x[:, :, 0, 2:4].sum(-1), y[:, :, 0, 2:4].sum(-1))
        if ad == "aynı":
            assert np.array_equal(x, y)


def rapor(s):
    t = s["zaman"]
    print(AD, "ölüm, hasar, gereksiz korunma, önlenen, yazma, çağrı")
    print("Dış müdahale öncesi kayıt", s["once"].sum(0).tolist(),
          "ilk A'da erken kayıt", ((t > 0) & (t <= g.BAS)).sum(),
          "yazım medyanı", np.median(t[t > 0]) if t.any() else "-",
          "B öncesi erken kol çağrıları", s["cagri"].sum())
    for ad in e.DUNYA:
        for son in ("B", "A", "B2"):
            key = ad+"/"+son
            y = s[key]
            t = s[key+"_ilk"]
            print(key, "çağıran", (t > 0).sum(0).tolist(), "medyan",
                  [float(np.median(x[x > 0])) if x.any() else None for x in t.T])
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(key, pencere, y[:, :, i].sum(0).tolist())
            if son != "B":
                toplam = s[ad+"/B"][:, :, -1, 0]+y[:, :, -1, 0]
                fark = toplam[:, 3]-toplam[:, 0]
                print(key, "iki bölüm ölüm", toplam.sum(0).tolist(),
                      "erken güncele göre az/eşit/fazla", (fark < 0).sum(),
                      (fark == 0).sum(), (fark > 0).sum())
            if key+"_tepe" in s:
                tepe = s[key+"_tepe"]
                a, b, c, d, u, n = s[key+"_say"].sum(0)
                print(key, "dış kayıt tanısı, açık/tümü eşik geçen",
                      (tepe >= 5).sum(0).tolist(), "tepe medyanları",
                      np.median(tepe, axis=0).round(4).tolist())
                print(key, "gözlem, açık, ayrık, ayrık açık, gereksiz korunma, ortalama |fark|",
                      int(n), int(a), int(b), int(c), int(d), round(u/n, 5))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(13, 22), default=[16])
    p.add_argument("--ara", nargs="+", type=int, choices=g.ARALAR, default=g.ARALAR)
    p.add_argument("--isabet", type=int, choices=(16, 32), default=32)
    args = p.parse_args()
    gs = args.grup
    if len(set(gs)) != len(gs) or len({(j-1)//3 for j in gs}) != 1:
        p.error("13–15, 16–18 veya 19–21 panelinden farklı gruplar seçin.")
    veriler = [dene(e.ortam(j), args.ara, args.isabet) for j in gs]
    for ara in args.ara:
        print("İsabet", args.isabet, "Gruplar", gs, "güvenli ara", ara)
        rapor({k: np.concatenate([v[ara][k] for v in veriler]) for k in veriler[0][ara]})
