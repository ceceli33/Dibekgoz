"""004I · Erken 16 üzerinde seçici keşif ve eşlenmiş rastgele kontrol."""
import argparse
import numpy as np
import DIBEKGOZ_004H as h

e, g, K = h.e, h.g, h.K
AD = ("mevcut", "rastgele", "seçici")


def dene(akim, grup, aralar=(0, 1024)):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    m = h.f.kur(3*n)
    m.update(hata=np.ones(3*n), iyi=np.zeros(3*n, int),
             bekle=np.zeros(n, int), hak=np.zeros(n, int))
    mod = np.full(3*n, 3)
    erken = np.ones(3*n, bool)
    para = np.random.default_rng(9100000+grup).integers(2, size=ev.shape, dtype=np.int8)
    rast, sec = slice(n, 2*n), slice(2*n, 3*n)

    def tur(a, i, j, k):
        o = ev[:, i]
        z = h.f.r.Z[o]
        def alarm(dilim):
            puan = np.einsum("bi,bi->b", z, a["u"][dilim, K])
            return (h.f.r.lojit(puan)*a["g"][dilim, K] > 1/6) & ~kes[:, i]
        eski = h.f.r.lojit(np.einsum("bi,bi->b", z, a["iz"][sec]))
        # Yalnız güncel alarm varken eski kayıt güvenli diyorsa ek risk al.
        # Zayıf ön kanıt ve bekleme süresi ek riskleri sınırlar.
        iste = (a["dolu"][sec] & (eski <= 1/6) & alarm(sec)
                & (a["kanit"][sec] >= .5) & (a["bekle"] == 0))
        a["bekle"][:] = np.where(iste, 7, np.maximum(0, a["bekle"]-1))
        # Eşlenmiş kontrol yalnız önceki turlarda verilen hakları harcayabilir.
        # Aday kontrolü görmez. Haklar bölüm sınırında silinmez.
        kullan = (a["hak"] > 0) & alarm(rast) & (para[:, i] == 1)
        a["hak"] += iste.astype(int)-kullan.astype(int)
        assert (a["hak"] >= 0).all()
        ek = np.concatenate((np.zeros(n, bool), kullan, iste))
        t = k[sat, o] if k is not None else np.zeros(n, bool)
        v, _, acik = h.adim(a, np.tile(o, 3), np.tile(kes[:, i], 3) | ek,
                            np.tile(su[:, j], 3), np.tile(t, 3), mod, erken, 16)
        assert acik[ek].all()
        return np.column_stack((v, ek, ek & v[:, 1])).reshape(3, n, 8).swapaxes(0, 1)

    def oyna(a, bas, ara, k, s, ad):
        y = np.stack([tur(a, e.c.N+j, g.BAS+ara+j, k) for j in range(bas, bas+512)])
        assert (y[:, :, :, [1, 3]].sum((0, 3)) == 128).all()
        c = y[:, :, :, 5]
        s[ad+"_ilk"] = np.where(c.any(0), c.argmax(0)+1, 0)
        s[ad] = np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)

    sonuc = {}
    gecmis = np.zeros((n, 3, 8), int)
    for i in range(g.BAS+max(aralar)):
        gecmis += tur(m, i, i, kur[0] if i < g.BAS else None)
        ara = i+1-g.BAS
        if ara not in aralar:
            continue
        s = {"geçmiş": gecmis.copy(), "kayıt": m["dolu"].reshape(3, n).T.copy()}
        for ad, k in zip(e.DUNYA, kur):
            b = e.kopya(m)
            oyna(b, 0, ara, k, s, ad+"/B")
            for son, hedef in (("A", kur[0]), ("B2", k)):
                a = e.kopya(b)
                key = ad+"/"+son
                oyna(a, 512, ara, hedef, s, key)
                toplam = gecmis+s[ad+"/B"][:, :, -1]+s[key][:, :, -1]
                assert np.array_equal(toplam[:, 2, 6]-toplam[:, 1, 6], a["hak"])
            x, y = s[ad+"/A"], s[ad+"/B2"]
            assert np.array_equal(x[:, :, 0, 2:4].sum(-1), y[:, :, 0, 2:4].sum(-1))
            if ad == "aynı":
                assert np.array_equal(x, y)
        sonuc[ara] = s
    return sonuc


def rapor(s):
    print(AD, "ölüm, hasar, gereksiz korunma, önlenen, yazma, çağrı, ek keşif, ek keşifte hasar")
    print("B öncesi kayıt", s["kayıt"].sum(0).tolist(), "geçmiş", s["geçmiş"].sum(0).tolist())
    for ad in e.DUNYA:
        for son in ("B", "A", "B2"):
            key = ad+"/"+son
            y, t = s[key], s[key+"_ilk"]
            print(key, "çağıran", (t > 0).sum(0).tolist(), "medyan",
                  [float(np.median(x[x > 0])) if x.any() else None for x in t.T])
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(key, pencere, y[:, :, i].sum(0).tolist())
            if son == "B":
                continue
            z = s[ad+"/B"][:, :, -1]+y[:, :, -1]
            print(key, "iki bölüm ölüm/ek keşif/ek hasar", z.sum(0)[:, [0, 6, 7]].tolist())
            tum = z+s["geçmiş"]
            esit = tum[:, 2, 6] == tum[:, 1, 6]
            print(key, "eşit kullanım sayısı ve bu alt kümede iki bölüm ölüm",
                  esit.sum(), z[esit, :, 0].sum(0).tolist())
            for j in (0, 1):
                fark = z[:, 2, 0]-z[:, j, 0]
                print(key, "seçici", AD[j], "karşısında az/eşit/fazla",
                      (fark < 0).sum(), (fark == 0).sum(), (fark > 0).sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(19, 25), default=[22])
    p.add_argument("--ara", nargs="+", type=int, choices=(0, 1024), default=(0, 1024))
    args = p.parse_args()
    gs = args.grup
    if len(set(gs)) != len(gs) or len({(j-1)//3 for j in gs}) != 1:
        p.error("19–21 veya 22–24 panelinden farklı gruplar seçin.")
    veriler = [dene(e.ortam(j), j, args.ara) for j in gs]
    for ara in args.ara:
        print("Gruplar", gs, "güvenli ara", ara)
        rapor({k: np.concatenate([v[ara][k] for v in veriler]) for k in veriler[0][ara]})
