"""004F · Tek ilişki kaydı ve deneyimle geri çağırma. Python, NumPy ve 004E."""
import argparse
import numpy as np
import DIBEKGOZ_004E as e

d, r = e.d, e.r
AD = ("güncel", "yalnız sakla", "yalnız g", "seçici", "dış geri")
K = 4  # 004D'nin birlikte kolu


def kur(n):
    a = d.kur(n)
    a.update(iz=np.zeros((n, 37)), isabet=np.zeros(n, int),
             dolu=np.zeros(n, bool), kanit=np.zeros(n))
    return a


def bellek(a, z, p, acik, hasar, mod):
    # Yalnız korunmadan gözlenen sonuçlar. Etiket, evre ve saat alınmaz.
    u, g = a["u"][:, K], a["g"][:, K]
    eski = r.lojit(np.einsum("bi,bi->b", z, a["iz"]))
    def puan(q):
        return np.log(np.clip(np.where(hasar, q, 1-q), .02, .98))
    fark = puan(eski)-puan(p)
    gozlem = acik & a["dolu"]
    a["kanit"][gozlem] = np.maximum(0, .95*a["kanit"][gozlem]+fark[gozlem])
    # Eşik aşıldığında değişiklik ancak bir sonraki karara yansır.
    sec = gozlem & (a["kanit"] >= 5) & ((mod == 2) | (mod == 3))
    a["kanit"][sec] = 0
    g[sec] = 1.
    al = sec & (mod == 3)
    u[al] = a["iz"][al]
    # Daha önce isabetli tahminleri olan ilişkinin geçerliliği düşünce sakla.
    bos = ~a["dolu"] & (mod != 0) & (mod != 4)
    a["isabet"] += bos & hasar & (p > .5)
    yaz = bos & acik & (a["isabet"] >= 8) & (g < .45)
    a["iz"][yaz] = u[yaz]
    a["dolu"][yaz] = True
    return yaz, sec


def adim(a, olay, kes, su, tehlike, mod):
    z = r.Z[olay]
    p = r.lojit(np.einsum("bi,bi->b", z, a["u"][:, K]))*a["g"][:, K]
    acik = (p <= 1/6) | kes
    v = d.adim(a, olay, kes, su, tehlike)[:, K]
    assert np.array_equal(acik, ~(v[:, 2] | v[:, 3]))
    yaz, sec = bellek(a, z, p, acik, v[:, 1], mod)
    return np.column_stack((v, yaz, sec))


def dene(akim):
    ev, kes, su, kurallar = akim
    n = len(ev)
    sat = np.arange(n)
    # Yazma öncesi davranış tüm kollarda aynı. Saklama tek başına etkisiz.
    a = kur(n)
    mod = np.full(n, 3)
    zaman = np.zeros(n, int)
    for i in range(e.c.N):
        o = ev[:, i]
        t = kurallar[0, sat, o] if i < e.b.BAS else np.zeros(n, bool)
        v = adim(a, o, kes[:, i], su[:, i], t, mod)
        zaman[v[:, 4]] = i+1
        # Geçmişi paylaşma ancak henüz hiç geri çağırma yoksa geçerli.
        assert not v[:, 5].any(), "Ayrı geçmiş gerekli"
    s = {"yazım": zaman}
    mod = np.repeat(np.arange(len(AD)), n)
    ilk = {key: np.tile(x, (len(AD),)+(1,)*(x.ndim-1)) for key, x in a.items()}
    for key in ("iz", "isabet", "dolu", "kanit"):
        ilk[key][(mod == 0) | (mod == 4)] = 0

    def oyna(m, bas, k):
        y = []
        for i in range(bas, bas+512):
            o = ev[:, i]
            x = [np.tile(j, len(AD)) for j in (o, kes[:, i], su[:, i], k[sat, o])]
            v = adim(m, *x, mod).reshape(len(AD), n, 6)
            assert np.array_equal(v[0, :, :4], v[1, :, :4])
            y.append(v)
        y = np.stack(y).swapaxes(1, 2)
        assert (y[:, :, :, [1, 3]].sum((0, 3)) == 128).all()
        sec = y[:, :, :, 5]
        gecikme = np.where(sec.any(0), sec.argmax(0)+1, 0)
        return gecikme, np.stack([y[0], y[:64].sum(0), y[-64:].sum(0), y.sum(0)], 2)

    for ad, k in zip(e.DUNYA, kurallar):
        m = e.kopya(ilk)
        s[ad+"/B_ilk"], s[ad+"/B"] = oyna(m, e.c.N, k)
        # Sadece dış kontrol evre sınırını bilir. Enerjiye dokunulmaz.
        for key in ("u", "g", "w"):
            m[key][mod == 4] = ilk[key][mod == 4]
        for son, hedef in (("A", kurallar[0]), ("B2", k)):
            s[ad+"/"+son+"_ilk"], s[ad+"/"+son] = oyna(e.kopya(m), e.c.N+512, hedef)
        if ad == "aynı":
            assert np.array_equal(s[ad+"/A"], s[ad+"/B2"])
        # İlk koruma kararı iki farklı gelecekten bağımsız olmalı.
        def koru(son):
            return s[ad+"/"+son][:, :, 0, 2:4].sum(-1)
        assert np.array_equal(koru("A"), koru("B2"))
    return s


def rapor(s):
    t = s["yazım"]
    print("B öncesi kayıt, ilk ve son yazım adımı", (t > 0).sum(),
          t[t > 0].min(initial=e.c.N+1), t.max())
    print(AD, " | ölüm, hasar, gereksiz korunma, önlenen, yazım, seçim")
    for ad in e.DUNYA:
        for son in ("B", "A", "B2"):
            key = ad+"/"+son
            y = s[key]
            for i, pencere in enumerate(("ilk karar", "ilk 64", "son 64", "512")):
                print(key, pencere, y[:, :, i].sum(0).tolist())
            t = s[key+"_ilk"][:, 3]
            print(key, "seçici çağıran sayısı, ilk çağrı medyanı",
                  (t > 0).sum(), np.median(t[t > 0]) if t.any() else "-")
            if son != "B":
                toplam = y[:, :, -1, 0]+s[ad+"/B"][:, :, -1, 0]
                f = toplam[:, 3]-toplam[:, 0]
                print(key, "iki bölüm ölüm", toplam.sum(0).tolist(),
                      "seçici güncele göre az/eşit/fazla", (f < 0).sum(),
                      (f == 0).sum(), (f > 0).sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", type=int, nargs="+", choices=range(7, 13), default=[10])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(g-1)//3 for g in gs}) != 1:
        p.error("7–9 veya 10–12 panelinden farklı gruplar seçin.")
    print("Gruplar", gs)
    sonuc = [dene(e.ortam(g)) for g in gs]
    rapor({k: np.concatenate([s[k] for s in sonuc]) for k in sonuc[0]})
