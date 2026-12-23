"""005E · Aynı anda diğer belleği seçmenin eylem ve sonuç maliyeti."""
import argparse
import numpy as np
import DIBEKGOZ_005D as d
from DIBEKGOZ_005D import (k, N, r, l, kararlar, zaman, ogret, takvim, kanit,
                           SIGMA, karar, hizli_sec, KOL, C, EGITIM)

TEST = (94, 95, 96)


def dort(p):
    return (-p).argsort(-1, kind="stable").argsort(-1) < 4


def panel(veri, grup, surekli, w):
    delta, z, f, sal, merak, durum, denetim, wa, wb, param = veri
    risk, oran, ara, _ = [a.copy() for a in durum]
    b = len(z[0])
    sat = np.arange(b)
    bx = np.concatenate([a[:, 0] for a, _ in denetim], 1)
    hata = np.concatenate([h for _, h in denetim], 1)
    blok = takvim(b, grup, surekli)
    assert (blok.sum(1) == 32).all()
    rng = np.random.default_rng(17000000+grup)
    gurultu = rng.normal(0, SIGMA, (b, 2, N, 5))
    ia, ib = np.zeros(b, int), np.zeros(b, int)
    stok, enerji = np.full((b, C), 24), np.full((b, C), 12)
    beden = np.zeros((b, C, 6), int)
    dogru = np.zeros((b, C), int)
    iz = np.zeros((b, C))
    hiz = np.zeros((b, 3))
    once = np.zeros_like(iz, bool)
    hatalar, tetik = [], []
    yavas, cabuk, son = np.zeros((3, b, 2))
    # Satırlar: tüm uyuşmazlık, hızlıya geçiş, doğru geçiş, yanlış geçiş.
    bes = np.zeros((b, 4, 8), int)
    dog = np.zeros((b, 4, 6), int)
    tur = np.zeros((b, 10), int)
    for B in blok.T:
        karsi, etiketler = [], []
        puan, hedef, yanlis = [], [], []
        olaylar = []
        for j in range(16):
            t = N+np.minimum(ia, N-1)
            u = np.minimum(ib, N-1)
            rt = np.broadcast_to(risk[sat, z[t, sat], None], stok.shape)
            xa = np.concatenate((l.girdi(stok, enerji, rt),
                np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None], (b, C, 2))), -1)
            g = np.where(B[:, None, None], bx[sat, u, None], xa)
            ses = gurultu[sat, B.astype(int), np.where(B, ib, ia)]
            q = kanit(g+ses[:, None], param[0])
            sec, iz, once, azalt, hiz = karar(q[:, :13], iz[:, :13], once[:, :13], hiz)
            simdi = q[:, 13:]
            yavas = yavas+simdi
            cabuk = cabuk+simdi
            uyusmaz = (yavas > 0) != (cabuk > 0)
            oz = np.stack((yavas, cabuk, simdi, son), -1)
            kullan = uyusmaz & hizli_sec(w, oz)
            sec = np.column_stack((sec, (yavas > 0) ^ kullan))
            azalt = np.column_stack((azalt, kullan))
            yavas, cabuk, son = .8*yavas, .5*cabuk, simdi.copy()
            olaylar.append(azalt)
            sec[:, 0] = B
            sec[:, 1] = rng.random(b) < .5
            yanlis.append(sec != B[:, None])
            pa, pb = r.p.olasilik(wa, g), r.p.olasilik(wb, g)
            puan.append(np.where(sec, pb, pa))
            # Yalnız ölçüm. Diğer puan ve görev doğruluğu seçiciye dönmez.
            degis = kullan[:, 0]
            iyi = sec[:, 13] == B
            kat = np.column_stack((uyusmaz[:, 0], degis, degis & iyi, degis & ~iyi))
            diger = np.where(sec[:, 13], pa[:, 13], pb[:, 13])
            karsi.append(diger)
            etiketler.append(kat)
            hedef.append(hata[sat, u])
            baz, erken = kararlar(stok, enerji, rt)
            olay = f[t, sat]
            git = (baz | (erken & (puan[-1] > .75)) | merak[t, sat, None]) & olay[:, None]
            st, en, v = l.beden(stok, enerji, git, sal[t, sat], delta[sat, t])
            # A'da aynı bedende ve aynı olayda yalnız çıkışı ters çevir.
            izin = puan[-1][:, 13] > .75
            uygun = erken[:, 13] & olay & ~merak[t, sat]
            fark = izin != (diger > .75)
            git2 = git[:, 13] ^ (uygun & fark)
            _, _, v2 = l.beden(stok[:, 13:14], enerji[:, 13:14],
                                 git2[:, None], sal[t, sat], delta[sat, t])
            net = v[:, 13].astype(int)-v2[:, 0].astype(int)
            olc = np.column_stack((np.ones(b, int), fark, uygun, git2 != git[:, 13],
                                   net[:, 3], net[:, 4], net[:, 5], net[:, 0]))
            bes[~B] += (kat[..., None]*olc[:, None])[~B]
            stok[~B], enerji[~B] = st[~B], en[~B]
            beden[~B] += v[~B]
            ara[~B] = np.where(olay[~B], 0, ara[~B]+1)
            oran[~B] += (olay[~B]-oran[~B])/32
            ia += ~B
            ib += B
        p = np.stack(puan, 1)
        izin = (-p).argsort(1, kind="stable").argsort(1) < 4
        assert (izin.sum(1) == 4).all()
        sonuc = (izin | ~np.stack(hedef, 1)[..., None]).sum(1)
        dogru[B] += sonuc[B]
        # B'de yalnız bir adayın çıkışını değiştir, tüm sıralamayı yenile.
        asil = p[:, :, 13]
        alt = np.stack(karsi, 1)
        maske = np.stack(etiketler, 1)
        gercek = np.stack(hedef, 1)
        kume = izin[:, :, 13]
        tek = dort(np.where(np.eye(16, dtype=bool), alt[:, None, :], asil[:, None, :]))
        eylem = (tek != kume[:, None]).any(2)
        delta_b = sonuc[:, 13, None]-(tek | ~gercek[:, None]).sum(2)
        assert (np.abs(delta_b) <= 1).all()
        olc = np.stack((np.ones_like(eylem), eylem, eylem & (delta_b == 0),
                        delta_b > 0, delta_b < 0, delta_b), -1)
        dog[B] += (maske[..., None]*olc[:, :, None]).sum(1)[B]
        # B değişimleri aynı turda birbirini etkileyebilir. Hepsini birlikte geri al.
        yalin = dort(np.where(maske[:, :, 1], alt, asil))
        # A bedenleri ayrışınca B turuna taşınan geçmiş iz de farklı olabilir.
        # Aynı izde geri alma ve bağımsız yavaş kol ayrı hesaplanır.
        assert np.array_equal(dort(asil), kume)
        kalinti = (yalin | ~gercek).sum(1)-sonuc[:, 3]
        toplam = sonuc[:, 13]-sonuc[:, 3]
        fark_b = sonuc[:, 13]-(yalin | ~gercek).sum(1)
        olc = np.column_stack((maske[:, :, 1].any(1), (kume != yalin).any(1),
                               fark_b > 0, fark_b < 0, fark_b, (kume & ~yalin).sum(1),
                               kalinti, (yalin != izin[:, :, 3]).any(1),
                               toplam, (kume != izin[:, :, 3]).any(1)))
        tur[B] += olc[B]
        tetik.append(np.stack(olaylar, 1))
        hatalar.append(np.stack(yanlis, 1))
    assert (ia == N).all() and (ib == N).all()
    assert np.array_equal(tur[:, 4]+tur[:, 6], tur[:, 8])
    assert np.array_equal(tur[:, 8], dogru[:, 13]-dogru[:, 3])
    for say in (bes, dog):
        assert np.array_equal(say[:, 1], say[:, 2]+say[:, 3])
    h = np.stack(hatalar, 1)
    assert np.array_equal(bes[:, 1, 0]+dog[:, 1, 0], np.stack(tetik, 1)[..., 13].sum((1, 2)))
    return dict(bes=bes, dog=dog, tur=tur, beden=beden, dogru=dogru, hata=h.sum((1, 2)))


def hazirla(akim, arka, grup, w=None):
    assert grup in (EGITIM if w is None else TEST)
    if w is None:
        return d.hazirla(akim, arka, grup)
    veri = ogret(akim, arka, grup)
    a, b = [panel(veri, grup, tip, w) for tip in (True, False)]
    return {tip+ad: h for tip, v in (("uzun", a), ("karışık", b)) for ad, h in v.items()}


def rapor(veriler):
    for tip in ("uzun", "karışık"):
        a, b, t, v, dgr, h = [np.concatenate([s[tip+ad] for s in veriler])
            for ad in ("bes", "dog", "tur", "beden", "dogru", "hata")]
        print(tip, "satırlar: ayrışan, hızlı seçilen, doğru hızlı, yanlış hızlı")
        print("A: sayı, eşik değişimi, uygun, eylem farkı, net yaklaşma/yemek/darbe/ölüm", a.sum(0))
        print("B: sayı, küme farkı, sonuç aynı, daha iyi, daha kötü, net doğru", b.sum(0))
        print("B turları: hızlı, küme farkı, iyi, kötü, net, değişen hak, geçmiş net, geçmiş küme, toplam net, toplam küme", t.sum(0))
        print("Yavaş, öğrenen: seçim hatası / ölüm / doğru")
        for y in (h, v[..., 0], dgr):
            print(y[:, [3, 13]].sum(0))
        idx = np.random.default_rng(50096).integers(len(t), size=(10000, len(t)))
        for ad, fark in (("ölüm", v[:, 13, 0]-v[:, 3, 0]), ("B aynı iz", t[:, 4]),
                         ("B toplam", t[:, 8])):
            print(ad, fark.sum(), np.percentile(fark[idx].sum(1), [2.5, 97.5]))


def kos(grup, w=None):
    akim = k.j.e.ortam(grup)
    arka = k.j.dene(akim, [0], akis=True)[0]
    return hazirla(akim, arka, grup, w)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kaydet", action="store_true")
    args = parser.parse_args()
    assert set(EGITIM).isdisjoint(TEST)
    a = np.concatenate([kos(i) for i in EGITIM])
    print("Eğitim ayrışması, hızlı doğru payı", len(a), a[:, 4].mean())
    w = d.egit(a[:, :4], a[:, 4])
    for agirlik in w:
        agirlik.setflags(write=False)
    veriler = []
    for grup in TEST:
        veri = kos(grup, w)
        if args.kaydet:
            np.savez_compressed(f"005E_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
