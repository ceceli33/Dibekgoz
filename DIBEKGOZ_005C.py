"""005C · Hızlı ve yavaş gözlem izleriyle görev seçimi."""
import argparse
import numpy as np
from DIBEKGOZ_005A import k, N, r, l, kararlar, zaman, ogret, takvim, kanit, SIGMA

KOL = ("doğru", "rastgele", "anlık", "sabit80", "sabit50",
       "tek çelişki", "çift çelişki", "sınırlı80",
       "sabit70", "eşit karışım", "hızlı1", "hızlı2", "anlık2")
C = len(KOL)


def karar(q, iz, once, hiz):
    # Yalnız geçmiş iz ve gözlem. Geçiş bayrağı, görev ve tur numarası yok.
    ters = q*iz < 0
    azalt = np.zeros_like(ters)
    azalt[:, 5] = ters[:, 5]
    azalt[:, 6] = ters[:, 6] & once[:, 6]
    puan = q+np.where(azalt, .25*iz, iz)
    yeni = puan*np.array([0, 0, 0, .8, .5, .8, .8, .8, .7, .8, .8, .8, .8])
    # 9–11 numaralı kollarda iki iz birbirinden bağımsız, seçimden etkilenmeden sürer.
    yavas = puan[:, 9:12]
    cabuk = hiz+q[:, 9:12]
    degistir = ((cabuk[:, 1:] > 0) != (yavas[:, 1:] > 0)) & (np.abs(cabuk[:, 1:]) >= [1., 2.])
    sec = puan > 0
    # Sabit kanıt akışında iki iz aynı ölçeğe getirilip ortalanır.
    sec[:, 9] = .2*yavas[:, 0]+.5*cabuk[:, 0] > 0
    sec[:, 10:12] ^= degistir
    # Sonradan eklenen kontrol. Hızlı bellek yerine tek gözlem.
    sec[:, 12] = np.where(np.abs(q[:, 12]) >= 2, q[:, 12] > 0, sec[:, 12])
    azalt[:, 9:] = sec[:, 9:] != (puan[:, 9:] > 0)
    yeni[:, 7] = np.clip(yeni[:, 7], -2, 2)
    return sec, yeni, ters, azalt, .5*cabuk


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
    iz = np.zeros((b, C))
    hiz = np.zeros((b, 3))
    once = np.zeros_like(iz, bool)
    hatalar, tetik = [], []
    for B in blok.T:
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
            sec, iz, once, azalt, hiz = karar(q, iz, once, hiz)
            olaylar.append(azalt)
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
            ara[~B] = np.where(olay[~B], 0, ara[~B]+1)
            oran[~B] += (olay[~B]-oran[~B])/32
            ia += ~B
            ib += B
        p = np.stack(puan, 1)
        izin = (-p).argsort(1, kind="stable").argsort(1) < 4
        assert (izin.sum(1) == 4).all()
        sonuc = (izin | ~np.stack(hedef, 1)[..., None]).sum(1)
        dogru[B] += sonuc[B]
        tetik.append(np.stack(olaylar, 1))
        hatalar.append(np.stack(yanlis, 1))
    assert (ia == N).all() and (ib == N).all()
    h = np.stack(hatalar, 1)
    degis = np.zeros_like(blok)
    degis[:, 1:] = blok[:, 1:] != blok[:, :-1]
    assert not h[..., 0].any()
    # Geçişten sonraki ilk 16 adımda ilk üç ardışık doğru seçimin bitişi.
    seri = ~np.lib.stride_tricks.sliding_window_view(h, 3, axis=2).any(-1)
    bitis = np.where(seri.any(2), seri.argmax(2)+3, 0)
    zayif = np.stack(tetik, 1)
    assert not zayif[:, 0, 0].any()
    sabit = ~degis
    sabit[:, 0] = False
    # Aynı beden durumunda yavaş seçimi değiştiren anların yerel etkisi.
    kazanc = zayif[..., 9:] & ~h[..., 9:]
    return dict(kazanc=kazanc.sum((1, 2)), devam=(zayif*sabit[..., None, None]).sum((1, 2)),
                ahata=(h*~blok[..., None, None]).sum((1, 2)), beden=beden, dogru=dogru, hata=h.sum((1, 2)),
                gecis=(h*degis[..., None, None]).sum(1), adet=degis.sum(1),
                sure=bitis*degis[..., None], tetik=zayif.sum((1, 2)),
                erken=(zayif[:, :, :4]*degis[..., None, None]).sum((1, 2)))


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
        v, d, h, g, a, t, tetik, erken = [np.concatenate([s[tip+ad] for s in veriler])
            for ad in ("beden", "dogru", "hata", "gecis", "adet", "sure", "tetik", "erken")]
        print(tip, "geçiş", a.sum())
        for alan in ("devam", "ahata"):
            print(alan, np.concatenate([s[tip+alan] for s in veriler]).sum(0))
        print("seçim %", (100*(1-h.mean(0)/(2*N))).round(3))
        print("1, 4, 8, 16. adım %", (100*(1-g.sum(0)[[0,3,7,15]]/a.sum())).round(2))
        ilk = g[:, :4].sum(1)
        print("ilk dört %", (100*(1-ilk.sum(0)/(4*a.sum()))).round(3))
        print("ilk dört dışı %", (100*(1-(h-ilk).sum(0)/(2*N*len(a)-4*a.sum()))).round(3))
        print("son dört kolda doğruya dönen", np.concatenate([s[tip+"kazanc"] for s in veriler]).sum(0))
        print("zayıflatma veya seçim değişimi, ilk dört içinde", tetik.sum(0), erken.sum(0))
        for i, ad in enumerate(KOL):
            ok = t[..., i][t[..., i] > 0]
            print(ad, "üç doğru sayısı, medyan", len(ok), np.median(ok) if len(ok) else "-")
        print("ölüm", v[..., 0].sum(0), "doğru", d.sum(0), "B %", (100*d.mean(0)/N).round(3))
        idx = np.random.default_rng(50090).integers(len(d), size=(10000, len(d)))
        for i, j in ((8, 3), (9, 3), (10, 3), (11, 3), (10, 8), (11, 8), (11, 12)):
            print(KOL[i], "eksi", KOL[j], "ilk dört doğru / tüm doğru / ölüm / B doğru")
            for x in (-ilk.astype(int), -h.astype(int), v[..., 0], d):
                z = x[:, i]-x[:, j]
                print(z.sum(), np.percentile(z[idx].sum(1), [2.5, 97.5]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grup", nargs="+", type=int, choices=(88, 89, 90), default=[88, 89, 90])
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
            np.savez_compressed(f"005C_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
