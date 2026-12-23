"""004G · Güvenli aranın saklama ve geri çağırmaya etkisi. Python ve NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004F as f

e = f.e
ARALAR = (0, 64, 1024)
AD = ("güncel", "004F", "dış kayıt")
BAS = e.b.BAS


def dene(akim, aralar=ARALAR):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    a = f.kur(n)
    sonuc = {}
    # A ve güvenli aranın ortak önekleri. Çağrı olursa bu paylaşım geçersizdir.
    mod = np.full(n, 3)
    for i in range(BAS+max(aralar)):
        o = ev[:, i]
        t = kur[0, sat, o] if i < BAS else np.zeros(n, bool)
        v = f.adim(a, o, kes[:, i], su[:, i], t, mod)
        assert not v[:, 5].any()
        ara = i+1-BAS
        if ara in aralar:
            sonuc[ara] = dallan(akim, a, ara)
    return sonuc


def dallan(akim, a, ara):
    ev, kes, su, kur = akim
    n = len(ev)
    sat = np.arange(n)
    mod = np.repeat([0, 3, 3], n)
    ilk = {k: np.tile(x, (3,)+(1,)*(x.ndim-1)) for k, x in a.items()}
    for key in ("iz", "isabet", "dolu", "kanit"):
        ilk[key][:n] = 0
    # Yalnız tanı koluna B'den hemen önce bir kayıt verilir. Çağrı 004F'ye ait.
    ilk["iz"][2*n:] = a["u"][:, f.K]
    ilk["dolu"][2*n:] = True
    ilk["kanit"][2*n:] = 0
    s = {"önce": a["dolu"].copy()}

    def oyna(m, bas, k, ad):
        y = []
        for j in range(bas, bas+512):
            # Olay ve keşif 004F ile eşlenir. Su hiç atlamadan ilerler.
            i = e.c.N+j
            o = ev[:, i]
            x = [np.tile(v, 3) for v in (o, kes[:, i], su[:, BAS+ara+j], k[sat, o])]
            y.append(f.adim(m, *x, mod).reshape(3, n, 6))
        y = np.stack(y).swapaxes(1, 2)
        assert (y[:, :, :, [1, 3]].sum((0, 3)) == 128).all()
        assert not y[:, :, [0, 2], 4].any()
        sec = y[:, :, :, 5]
        s[ad+"_ilk"] = np.where(sec.any(0), sec.argmax(0)+1, 0)
        s[ad] = np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)

    for ad, k in zip(e.DUNYA, kur):
        m = e.kopya(ilk)
        oyna(m, 0, k, ad+"/B")
        s[ad+"/dolu"] = m["dolu"].reshape(3, n).T.copy()
        assert np.array_equal(s[ad+"/dolu"][:, 1],
                              s["önce"] | (s[ad+"/B"][:, 1, -1, 4] > 0))
        for son, hedef in (("A", kur[0]), ("B2", k)):
            oyna(e.kopya(m), 512, hedef, ad+"/"+son)
        x, y = s[ad+"/A"], s[ad+"/B2"]
        assert np.array_equal(x[:, :, 0, 2:4].sum(-1), y[:, :, 0, 2:4].sum(-1))
        if ad == "aynı":
            assert np.array_equal(x, y)
    return s


def rapor(s):
    print("B öncesi kayıt", s["önce"].sum(), "/", len(s["önce"]))
    print(AD, "| ölüm, hasar, gereksiz korunma, önlenen, kayıt, çağrı")
    for ad in e.DUNYA:
        dolu = s[ad+"/dolu"][:, 1]
        print(ad, "B sonu kayıt", dolu.sum())
        for son in ("B", "A", "B2"):
            key = ad+"/"+son
            y = s[key]
            t = s[key+"_ilk"]
            print(key, "çağıran", (t > 0).sum(0).tolist(),
                  "medyan", [float(np.median(x[x > 0])) if x.any() else None for x in t.T])
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(key, pencere, y[:, :, i].sum(0).tolist())
            if son == "B":
                continue
            toplam = s[ad+"/B"][:, :, -1, 0]+y[:, :, -1, 0]
            print(key, "iki bölüm ölüm", toplam.sum(0).tolist())
            for j in (1, 2):
                fark = toplam[:, j]-toplam[:, 0]
                print(AD[j], "güncele göre az/eşit/fazla",
                      (fark < 0).sum(), (fark == 0).sum(), (fark > 0).sum())
            if son == "A":
                for durum, sec in (("boş", ~dolu), ("dolu", dolu)):
                    for cagir in (False, True):
                        maske = sec & ((t[:, 1] > 0) == cagir)
                        print(ad, "dönüş başı", durum, "004F çağrı", cagir,
                              "sayı", maske.sum(), "dönüş ölümleri",
                              y[maske, :, -1, 0].sum(0).tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(10, 16), default=[13])
    p.add_argument("--ara", nargs="+", type=int, choices=ARALAR, default=ARALAR)
    args = p.parse_args()
    gs = args.grup
    if len(set(gs)) != len(gs) or len({(g-1)//3 for g in gs}) != 1:
        p.error("10–12 veya 13–15 panelinden farklı gruplar seçin.")
    veriler = [dene(e.ortam(g), args.ara) for g in gs]
    for ara in args.ara:
        print("Gruplar", gs, "güvenli ara", ara)
        rapor({k: np.concatenate([v[ara][k] for v in veriler]) for k in veriler[0][ara]})
