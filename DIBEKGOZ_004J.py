"""004J · Ayrışan alarm kararlarında geri çağırma kanıtı. CPU, NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004H as h

e, g, K = h.e, h.g, h.K
AD = ("erken16", "004I", "ayrık", "ayrık+keşif")


def dene(akim, aralar=(0, 1024), *, akis=False):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    N = n*len(AD)
    m = h.f.kur(N)
    m.update(hata=np.ones(N), iyi=np.zeros(N, int), bekle=np.zeros(N, int),
             genel=np.zeros(N), izleme=np.zeros((3, n)))
    erken = np.ones(N, bool)
    filtre = np.repeat([False, False, True, True], n)
    kesfet = np.repeat([False, True, False, True], n)
    ref = slice(n, 2*n)

    def tur(a, i, j, k):
        o = ev[:, i]
        olay = np.tile(o, 4)
        z = h.f.r.Z[olay]
        p = h.f.r.lojit(np.einsum("bi,bi->b", z, a["u"][:, K]))*a["g"][:, K]
        eski = h.f.r.lojit(np.einsum("bi,bi->b", z, a["iz"]))
        dolu = a["dolu"].copy()
        ayrik = (p > 1/6) != (eski > 1/6)
        normal = np.tile(kes[:, i], 4)
        # Keşif ön koşulu tüm açık sonuçlara bakmaya devam eder.
        ek = (kesfet & dolu & ~normal & (p > 1/6) & (eski <= 1/6)
              & (a["genel"] >= .5) & (a["bekle"] == 0))
        a["bekle"][:] = np.where(ek, 7, np.maximum(0, a["bekle"]-1))
        dur = filtre & dolu & ~ayrik
        once = a["kanit"].copy()
        # mod=0 çağrıyı engeller. Öğrenme sürer, sonra yalnız kanıt geri alınır.
        t = k[sat, o] if k is not None else np.zeros(n, bool)
        v, _, acik = h.adim(a, olay, normal | ek, np.tile(su[:, j], 4),
                            np.tile(t, 4), np.where(dur, 0, 3), erken, 16)
        a["kanit"][dur] = once[dur]
        assert not (v[filtre, 5] & ~ayrik[filtre]).any()
        def log(q):
            return np.log(np.clip(np.where(v[:, 1], q, 1-q), .02, .98))
        fark = log(eski)-log(p)
        bak = acik & dolu
        a["genel"][bak] = np.maximum(0, .95*a["genel"][bak]+fark[bak])
        a["genel"][v[:, 5]] = 0
        assert np.array_equal(a["genel"][~filtre], a["kanit"][~filtre])
        # 004I üzerinde davranışı etkilemeyen üç puan: tam, aynı alarmda
        # yalnız sönüm, aynı alarmda dondurma. Gerçek çağrıda hepsi sıfırlanır.
        puan = a["izleme"]
        b, d, x = bak[ref], ayrik[ref], fark[ref]
        puan[0, b] = np.maximum(0, .95*puan[0, b]+x[b])
        puan[1, b] = np.maximum(0, .95*puan[1, b]+x[b]*d[b])
        q = b & d
        puan[2, q] = np.maximum(0, .95*puan[2, q]+x[q])
        tepe = puan.T.copy()
        puan[:, v[ref, 5]] = 0
        assert np.array_equal(puan[0], a["kanit"][ref])
        y = np.column_stack((v, ek, ek & v[:, 1], bak & ayrik))
        return y.reshape(4, n, 9).swapaxes(0, 1), tepe

    def oyna(a, bas, ara, k, s, ad):
        y, tan = zip(*(tur(a, e.c.N+j, g.BAS+ara+j, k) for j in range(bas, bas+512)))
        y = np.stack(y)
        assert (y[:, :, :, [1, 3]].sum((0, 3)) == 128).all()
        if akis:
            # 004K için yalnız sonuçları dışarı ver. Karar girdileri değişmez.
            s[ad+"_akis"] = y[:, :, 3, :4].swapaxes(0, 1).copy()
        c = y[:, :, :, 5]
        s[ad+"_ilk"] = np.where(c.any(0), c.argmax(0)+1, 0)
        s[ad] = np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)
        s[ad+"_tepe"] = np.maximum.reduce(tan)

    sonuc = {}
    gecmis = np.zeros((n, 4, 9), int)
    for i in range(g.BAS+max(aralar)):
        gecmis += tur(m, i, i, kur[0] if i < g.BAS else None)[0]
        ara = i+1-g.BAS
        if ara not in aralar:
            continue
        s = {"geçmiş": gecmis.copy(), "kayıt": m["dolu"].reshape(4, n).T.copy()}
        for ad, k in zip(e.DUNYA, kur):
            b = e.kopya(m)
            oyna(b, 0, ara, k, s, ad+"/B")
            for son, hedef in (("A", kur[0]), ("B2", k)):
                oyna(e.kopya(b), 512, ara, hedef, s, ad+"/"+son)
            x, y = s[ad+"/A"], s[ad+"/B2"]
            assert np.array_equal(x[:, :, 0, 2:4].sum(-1), y[:, :, 0, 2:4].sum(-1))
            if ad == "aynı":
                assert np.array_equal(x, y)
        sonuc[ara] = s
    return sonuc


def rapor(s):
    print(AD, "ölüm, hasar, gereksiz korunma, önlenen, yazma, çağrı, ek keşif, ek hasar, açık ayrışma")
    print("Kayıt", s["kayıt"].sum(0).tolist(), "geçmiş", s["geçmiş"].sum(0).tolist())
    for ad in e.DUNYA:
        for son in ("B", "A", "B2"):
            key = ad+"/"+son
            y, t = s[key], s[key+"_ilk"]
            print(key, "çağıran", (t > 0).sum(0).tolist(), "medyan",
                  [float(np.median(x[x > 0])) if x.any() else None for x in t.T])
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(key, pencere, y[:, :, i].sum(0).tolist())
            tepe = s[key+"_tepe"]
            print(key, "004I tam/sönüm/dondurma eşik ve tepe medyanı",
                  (tepe >= 5).sum(0).tolist(), np.median(tepe, axis=0).round(4).tolist())
            if son == "B":
                continue
            z = s[ad+"/B"][:, :, -1]+y[:, :, -1]
            print(key, "toplam ölüm/hasar/ek keşif/ek hasar", z.sum(0)[:, [0, 1, 6, 7]].tolist())
            for j in (0, 1):
                fark = z[:, j+2, 0]-z[:, j, 0]
                print(key, AD[j+2], AD[j], "karşısında az/eşit/fazla",
                      (fark < 0).sum(), (fark == 0).sum(), (fark > 0).sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(22, 28), default=[25])
    p.add_argument("--ara", nargs="+", type=int, choices=(0, 1024), default=(0, 1024))
    args = p.parse_args()
    gs = args.grup
    if len(set(gs)) != len(gs) or len({(j-1)//3 for j in gs}) != 1:
        p.error("22–24 veya 25–27 panelinden farklı gruplar seçin.")
    veriler = [dene(e.ortam(j), args.ara) for j in gs]
    for ara in args.ara:
        print("Gruplar", gs, "güvenli ara", ara)
        rapor({k: np.concatenate([v[ara][k] for v in veriler]) for k in veriler[0][ara]})
