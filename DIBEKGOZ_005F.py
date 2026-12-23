"""005F · Doğrulamada görev etiketi ile eylem sonucu öğrenimini karşılaştır."""
import argparse
import numpy as np
from DIBEKGOZ_005E import (d, k, N, r, l, kararlar, zaman, ogret, takvim,
                           kanit, SIGMA, hizli_sec, EGITIM, dort)

TEST = (97, 98, 99)
KOL = ("doğru", "yavaş", "005D görev", "sonuç", "karıştırılmış sonuç",
       "eş örnek görev", "ayrışmada B")


def egit(a):
    # Satır: dört özellik, hızlı iz doğru mu, görev B mi, küme değişti mi, doğru farkı.
    sec = (a[:, 5] == 1) & (a[:, 7] != 0)
    b = a[sec]
    assert (b[:, 6] == 1).all() and (np.abs(b[:, 7]) == 1).all()
    print("Tüm ayrışma / B / küme farkı / puan farkı / hızlı daha iyi",
          len(a), int(a[:, 5].sum()), int(a[:, 6].sum()), len(b), int((b[:, 7] > 0).sum()))
    eski = d.egit(a[:, :4], a[:, 4])
    sonuc = d.egit(b[:, :4], (b[:, 7] > 0).astype(float))
    es = d.egit(b[:, :4], b[:, 4])
    w = [np.stack((i[0], j[0], j[1], h[0])) for i, j, h in zip(eski, sonuc, es)]
    for u in w:
        assert np.isfinite(u).all()
        u.setflags(write=False)
    return w


def panel(veri, grup, uzun, w):
    delta, z, f, sal, merak, durum, denetim, wa, wb, param = veri
    risk, oran, ara, _ = [a.copy() for a in durum]
    b = len(z[0])
    sat = np.arange(b)
    bx = np.concatenate([a[:, 0] for a, _ in denetim], 1)
    hata = np.concatenate([h for _, h in denetim], 1)
    blok = takvim(b, grup, uzun)
    rng = np.random.default_rng(17000000+grup)
    ses = rng.normal(0, SIGMA, (b, 2, N, 5))
    ia, ib = np.zeros(b, int), np.zeros(b, int)
    c = 1 if w is None else len(KOL)
    stok = np.full((b, c), 24)
    enerji = np.full_like(stok, 12)
    beden = np.zeros((b, c, 6), int)
    dogru, yanlis, hizli, b_secim = np.zeros((4, b, c), int)
    yavas, cabuk, son = np.zeros((3, b, c))
    veri_egitim = []
    tani = np.zeros((b, 4), int)
    for B in blok.T:
        puan, hedef, karsi, satir = [], [], [], []
        for j in range(16):
            t = N+np.minimum(ia, N-1)
            u = np.minimum(ib, N-1)
            rt = np.broadcast_to(risk[sat, z[t, sat], None], stok.shape)
            xa = np.concatenate((l.girdi(stok, enerji, rt),
                np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None], (b, c, 2))), -1)
            g = np.where(B[:, None, None], bx[sat, u, None], xa)
            q = kanit(g+ses[sat, B.astype(int), np.where(B, ib, ia)][:, None], param[0])
            yavas, cabuk = yavas+q, cabuk+q
            ayri = (yavas > 0) != (cabuk > 0)
            oz = np.stack((yavas, cabuk, q, son), -1)
            sec = yavas > 0
            if w is None:
                # 005D ile aynı yavaş geçmiş. Hızlı alternatif yalnız puanlanır.
                satir.append((ayri[:, 0], oz[:, 0], (cabuk[:, 0] > 0) == B))
            else:
                sec[:, 0] = B
                sec[:, 2:6] ^= ayri[:, 2:6] & hizli_sec(w, oz[:, 2:6])
                sec[:, 6] |= ayri[:, 6]
                # Yalnız sonuç kolunun kendi gözlemindeki ayrışmaları say.
                tani += np.column_stack((ayri[:, 3], ayri[:, 3] & sec[:, 3],
                    ayri[:, 3] & B, ayri[:, 3] & ~B & sec[:, 3]))
            hizli += sec != (yavas > 0)
            b_secim += sec
            yanlis += sec != B[:, None]
            yavas, cabuk, son = .8*yavas, .5*cabuk, q.copy()
            pa, pb = r.p.olasilik(wa, g), r.p.olasilik(wb, g)
            puan.append(np.where(sec, pb, pa))
            if w is None:
                karsi.append(np.where(sec[:, 0], pa[:, 0], pb[:, 0]))
            hedef.append(hata[sat, u])
            baz, erken = kararlar(stok, enerji, rt)
            olay = f[t, sat]
            git = (baz | (erken & (puan[-1] > .75)) | merak[t, sat, None]) & olay[:, None]
            st, en, v = l.beden(stok, enerji, git, sal[t, sat], delta[sat, t])
            stok[~B], enerji[~B] = st[~B], en[~B]
            beden[~B] += v[~B]
            ara[~B] = np.where(olay[~B], 0, ara[~B]+1)
            oran[~B] += (olay[~B]-oran[~B])/32
            ia += ~B
            ib += B
        p = np.stack(puan, 2)
        izin = dort(p)
        assert (izin.sum(2) == 4).all()
        gercek = np.stack(hedef, 1)
        sonuc = (izin | ~gercek[:, None]).sum(2)
        dogru[B] += sonuc[B]
        if w is None:
            # Tur bittikten sonra bir defada yalnız bir adayın puanını değiştir.
            alt = np.stack(karsi, 1)
            diger = dort(np.where(np.eye(16, dtype=bool), alt[:, None, :], p))
            fark = (diger | ~gercek[:, None]).sum(2)-sonuc
            eylem = (diger != izin).any(2)
            for j, (al, x, et) in enumerate(satir):
                veri_egitim.append(np.column_stack((x[al], et[al], B[al],
                    (B & eylem[:, j])[al], (B*fark[:, j])[al])))
    assert (ia == N).all() and (ib == N).all()
    if w is None:
        return np.concatenate(veri_egitim)
    return dict(tani=tani, beden=beden, dogru=dogru, hata=yanlis, hizli=hizli, bsec=b_secim)


def hazirla(akim, arka, grup, w=None):
    assert grup in (EGITIM if w is None else TEST)
    veri = ogret(akim, arka, grup)
    a, b = [panel(veri, grup, tip, w) for tip in (True, False)]
    if w is None:
        return np.concatenate((a, b))
    return {tip+ad: h for tip, v in (("uzun", a), ("karışık", b)) for ad, h in v.items()}


def rapor(veriler):
    print(KOL)
    for tip in ("uzun", "karışık"):
        a, b, h, hiz, sec = [np.concatenate([s[tip+ad] for s in veriler])
                             for ad in ("beden", "dogru", "hata", "hizli", "bsec")]
        print("Sonuç ayrışma, B seçti, gerçek B, A iken B seçti", np.concatenate([s[tip+"tani"] for s in veriler]).sum(0))
        print(tip, "ölüm, enerji, açlık, yaklaşma, yemek, darbe", a.sum(0))
        print("B doğru", b.sum(0), "yüzde", (100*b.mean(0)/N).round(3))
        print("seçim %", (100*(1-h.mean(0)/(2*N))).round(3))
        print("hızlı kullanım, B seçimi", hiz.sum(0), sec.sum(0))
        idx = np.random.default_rng(50099).integers(len(b), size=(10000, len(b)))
        for j in (2, 1, 4, 5, 6):
            print("Sonuç eksi", KOL[j], "doğru / ölüm / açlık")
            for veri in (b, a[..., 0], a[..., 2]):
                fark = veri[:, 3]-veri[:, j]
                print(fark.sum(), np.percentile(fark[idx].sum(1), [2.5, 97.5]))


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
    w = egit(a)
    for agirlik in w:
        agirlik.setflags(write=False)
    veriler = []
    for grup in TEST:
        veri = kos(grup, w)
        if args.kaydet:
            np.savez_compressed(f"005F_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
