"""005A · Benzer gözlemlerde kısa süreli bellek ve görev geçişleri."""
import argparse
import numpy as np
from DIBEKGOZ_004Z import k, N, r, l, kararlar, zaman, ogret

KOL = ("doğru", "rastgele", "anlık", "gözlem", "sonuç", "ikisi", "ters sonuç")
C = len(KOL)
SIGMA = .8


def takvim(b, grup, surekli):
    rng = np.random.default_rng(16000000+grup)
    if not surekli:
        return rng.random((b, 64)).argsort(1) < 32
    # Görev başına on parça, her parça 1 ila 23 tur. Başlangıç rastgele.
    yol = []
    for _ in range(b):
        boy = [np.diff(np.r_[0, np.sort(rng.choice(31, 9, replace=False)+1), 32])
               for _ in range(2)]
        yol.append(np.repeat((np.arange(20)+rng.integers(2)) % 2,
                              np.stack(boy, 1).ravel()))
    return np.array(yol, bool)


def kanit(g, param):
    ort, var = param
    var = var[:, None]+SIGMA**2
    hata = g[:, :, None]-ort[:, None]
    maliyet = (np.log(var)+hata**2/var).sum(-1)
    return np.clip((maliyet[..., 0]-maliyet[..., 1])/2, -3., 3.)


def panel(veri, grup, surekli):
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
    iz, geri = np.zeros((2, b, C))
    hatalar, anlik = [], []
    for B in blok.T:
        puan, hedef, yanlis = [], [], []
        kayip = np.zeros_like(dogru)
        for j in range(16):
            t = N+np.minimum(ia, N-1)
            u = np.minimum(ib, N-1)
            rt = np.broadcast_to(risk[sat, z[t, sat], None], stok.shape)
            xa = np.concatenate((l.girdi(stok, enerji, rt),
                np.broadcast_to(np.stack((2*oran-1, zaman(ara)), -1)[:, None], (b, C, 2))), -1)
            g = np.where(B[:, None, None], bx[sat, u, None], xa)
            ses = gurultu[sat, B.astype(int), np.where(B, ib, ia)]
            q = kanit(g+ses[:, None], param[0])
            anlik.append(q[:, 2])
            # Görev bilgisi yalnız doğru kontrolüne gider. Geri bildirim tur sonunda gelir.
            sec = (q+iz+geri) > 0
            sec[:, 0] = B
            sec[:, 1] = rng.random(b) < .5
            yanlis.append(sec != B[:, None])
            puan.append(np.where(sec, r.p.olasilik(wb, g), r.p.olasilik(wa, g)))
            hedef.append(hata[sat, u])
            baz, erken = kararlar(stok, enerji, rt)
            olay = f[t, sat]
            git = (baz | (erken & (puan[-1] > .75)) | merak[t, sat, None]) & olay[:, None]
            st, en, v = l.beden(stok, enerji, git, sal[t, sat], delta[sat, t])
            stok[~B], enerji[~B] = st[~B], en[~B]
            beden[~B] += v[~B]
            kayip[~B] += v[~B, :, 0]
            ara[~B] = np.where(olay[~B], 0, ara[~B]+1)
            oran[~B] += (olay[~B]-oran[~B])/32
            ia += ~B
            ib += B
            iz[:, [3, 5, 6]] = .8*(iz[:, [3, 5, 6]]+q[:, [3, 5, 6]])
            geri *= .8
        p = np.stack(puan, 1)
        izin = (-p).argsort(1, kind="stable").argsort(1) < 4
        assert (izin.sum(1) == 4).all()
        sonuc = (izin | ~np.stack(hedef, 1)[..., None]).sum(1)
        dogru[B] += sonuc[B]
        kayip[B] = 16-sonuc[B]
        # Ortak sayacın birimi A'da ölüm, B'de yanlış yanıttır.
        # Sabit varsayım: olumsuz olay olasılığı A'da .02, B'de .12.
        ipucu = np.clip(kayip*np.log(.12/.02)+(16-kayip)*np.log(.88/.98), -2, 2)
        geri = ipucu*np.array([0, 0, 0, 0, 1, 1, -1])
        hatalar.append(np.stack(yanlis, 1))
    assert (ia == N).all() and (ib == N).all()
    h = np.stack(hatalar, 1)
    degis = np.zeros_like(blok)
    degis[:, 1:] = blok[:, 1:] != blok[:, :-1]
    assert not h[..., 0].any()
    # Geçişten sonraki ilk 16 adımda ilk üç ardışık doğru seçimin bitişi.
    seri = ~np.lib.stride_tricks.sliding_window_view(h, 3, axis=2).any(-1)
    bitis = np.where(seri.any(2), seri.argmax(2)+3, 0)
    # Sonradan eklenen kontrol. Aynı anlık kanıt ve etiket çiftlerini karıştır.
    # Burada beden yürütülmez, yalnız seçim doğruluğu ölçülür.
    q = np.stack(anlik, 1)
    perm = np.random.default_rng(18000000+grup).random(q.shape).argsort(1)
    karisik = np.take_along_axis(q, perm, 1)
    etiket = np.take_along_axis(np.repeat(blok, 16, axis=1), perm, 1)
    assert np.array_equal(((karisik > 0) != etiket).sum(1), h[:, :, :, 2].sum((1, 2)))
    bellek, isabet = np.zeros(b), np.zeros(b, int)
    for simdi, gercek in zip(karisik.T, etiket.T):
        isabet += ((simdi+bellek > 0) == gercek)
        bellek = .8*(bellek+simdi)
    return dict(karisik=isabet, beden=beden, dogru=dogru, hata=h.sum((1, 2)),
                gecis=(h*degis[..., None, None]).sum(1), adet=degis.sum(1),
                sure=bitis*degis[..., None])


def dene(akim, arka, grup):
    veri = ogret(akim, arka, grup)
    a, b = [panel(veri, grup, tip) for tip in (True, False)]
    for ad in ("beden", "dogru", "hata"):
        for j in (0, 2):
            assert np.array_equal(a[ad][:, j], b[ad][:, j])
    return {tip+ad: h for tip, v in (("uzun", a), ("karışık", b)) for ad, h in v.items()}


def rapor(veriler):
    print(KOL)
    for tip in ("uzun", "karışık"):
        v, d, h, g, a, t = [np.concatenate([s[tip+ad] for s in veriler])
                             for ad in ("beden", "dogru", "hata", "gecis", "adet", "sure")]
        print(tip, "geçiş", a.sum())
        print("Adımlar karıştırılınca iz %", 100*np.concatenate([u[tip+"karisik"] for u in veriler]).mean()/(2*N))
        print("seçim %", (100*(1-h.mean(0)/(2*N))).round(3))
        print("1, 4, 8, 16. adım %", (100*(1-g.sum(0)[[0,3,7,15]]/a.sum())).round(2))
        print("ilk 16 geçiş %", (100*(1-g.sum((0,1))/(16*a.sum()))).round(2))
        for i, ad in enumerate(KOL):
            ok = t[..., i][t[..., i] > 0]
            print(ad, "üç doğru sayısı, medyan", len(ok), np.median(ok) if len(ok) else "-")
        print("ölüm", v[..., 0].sum(0), "doğru", d.sum(0), "B %", (100*d.mean(0)/N).round(3))
        idx = np.random.default_rng(50084).integers(len(d), size=(10000, len(d)))
        for i, j in ((3, 2), (4, 2), (5, 2), (5, 3), (5, 6)):
            print(KOL[i], "eksi", KOL[j], "seçim doğru / ölüm / B doğru")
            for x in (-1*h.astype(int), v[..., 0], d):
                z = x[:, i]-x[:, j]
                print(z.sum(), np.percentile(z[idx].sum(1), [2.5, 97.5]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(82, 83, 84), default=[82, 83, 84])
    parser.add_argument("--kaydet", action="store_true")
    args = parser.parse_args()
    if len(set(args.grup)) != len(args.grup):
        parser.error("Gruplar farklı olmalı.")
    veriler = []
    for grup in args.grup:
        akim = k.j.e.ortam(grup)
        arka = k.j.dene(akim, [0], akis=True)[0]
        veri = dene(akim, arka, grup)
        if args.kaydet:
            np.savez_compressed(f"005A_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
