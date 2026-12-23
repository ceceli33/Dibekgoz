"""005D · İki gözlem izi arasında gözetimli seçim."""
import argparse
import numpy as np
from DIBEKGOZ_005C import (k, N, r, l, kararlar, zaman, ogret, takvim, kanit,
                          SIGMA, karar, KOL as KONTROL)

EGITIM = (88, 89, 90)
TEST = (91, 92, 93)
KOL = KONTROL+("öğrenen", "karışık etiket")
C = len(KOL)


def egit(x, y):
    # 4-8-1, iki eş başlangıç. Kontrol hedefleri örnekler arasında karıştırılır.
    rng = np.random.default_rng(51093)
    hedef = np.stack((y, rng.permutation(y)), 1).astype(float)
    w = [rng.normal(0, .5, (4, 8)), np.zeros((1, 8)),
         rng.normal(0, .2, (8, 1)), np.zeros((1, 1))]
    w = [np.stack((a, a)) for a in w]
    m, v = ([np.zeros_like(a) for a in w] for _ in range(2))
    t = 0
    for _ in range(16):
        for ids in np.array_split(rng.permutation(len(x)), max(1, len(x)//512)):
            t += 1
            xx = x[ids]
            h = np.tanh(xx @ w[0]+w[1])
            p = k.j.h.f.r.lojit(h @ w[2]+w[3])
            d = (p-hedef[ids].T[..., None])/len(ids)
            dh = (d @ w[2].transpose(0, 2, 1))*(1-h*h)
            grad = (xx.T @ dh, dh.sum(1, keepdims=True), h.transpose(0, 2, 1) @ d,
                    d.sum(1, keepdims=True))
            for a, m1, m2, g in zip(w, m, v, grad):
                m1[:] = .9*m1+.1*g
                m2[:] = .999*m2+.001*g*g
                a -= .01*(m1/(1-.9**t))/(np.sqrt(m2/(1-.999**t))+1e-8)
    assert all(np.isfinite(a).all() for a in w)
    return w


def hizli_sec(w, x):
    h = np.tanh(x.transpose(1, 0, 2) @ w[0]+w[1])
    return ((h @ w[2]+w[3])[..., 0] > 0).T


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
    hatalar, tetik, ornek, ayrik = [], [], [], []
    yavas, cabuk, son = np.zeros((3, b, 2))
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
            sec, iz, once, azalt, hiz = karar(q[:, :13], iz[:, :13], once[:, :13], hiz)
            simdi = q[:, 13:]
            yavas = yavas+simdi
            cabuk = cabuk+simdi
            uyusmaz = (yavas > 0) != (cabuk > 0)
            oz = np.stack((yavas, cabuk, simdi, son), -1)
            if w is None:
                # Etiket yalnız eğitim geçmişinden. Bu kolda beden yavaş izle yürür.
                al = uyusmaz[:, 0]
                ornek.append(np.column_stack((oz[al, 0], (cabuk[al, 0] > 0) == B[al])))
                kullan = np.zeros_like(uyusmaz)
            else:
                kullan = uyusmaz & hizli_sec(w, oz)
            sec = np.column_stack((sec, (yavas > 0) ^ kullan))
            azalt = np.column_stack((azalt, kullan))
            ayrik.append(uyusmaz)
            yavas, cabuk, son = .8*yavas, .5*cabuk, simdi.copy()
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
    if w is None:
        assert np.array_equal(beden[:, 3], beden[:, 13])
        return np.concatenate(ornek)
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
    return dict(ayrik=np.stack(ayrik).sum(0), kazanc=kazanc.sum((1, 2)), devam=(zayif*sabit[..., None, None]).sum((1, 2)),
                ahata=(h*~blok[..., None, None]).sum((1, 2)), beden=beden, dogru=dogru, hata=h.sum((1, 2)),
                gecis=(h*degis[..., None, None]).sum(1), adet=degis.sum(1),
                sure=bitis*degis[..., None], tetik=zayif.sum((1, 2)),
                erken=(zayif[:, :, :4]*degis[..., None, None]).sum((1, 2)))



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
        v, d, h, g, a, t, tetik, erken = [np.concatenate([s[tip+ad] for s in veriler])
            for ad in ("beden", "dogru", "hata", "gecis", "adet", "sure", "tetik", "erken")]
        print(tip, "geçiş", a.sum())
        print("Ayrışma", np.concatenate([s[tip+"ayrik"] for s in veriler]).sum(0))
        for alan in ("devam", "ahata"):
            print(alan, np.concatenate([s[tip+alan] for s in veriler]).sum(0))
        print("seçim %", (100*(1-h.mean(0)/(2*N))).round(3))
        print("1, 4, 8, 16. adım %", (100*(1-g.sum(0)[[0,3,7,15]]/a.sum())).round(2))
        ilk = g[:, :4].sum(1)
        print("ilk dört %", (100*(1-ilk.sum(0)/(4*a.sum()))).round(3))
        print("ilk dört dışı %", (100*(1-(h-ilk).sum(0)/(2*N*len(a)-4*a.sum()))).round(3))
        print("son altı kolda doğruya dönen", np.concatenate([s[tip+"kazanc"] for s in veriler]).sum(0))
        print("zayıflatma veya seçim değişimi, ilk dört içinde", tetik.sum(0), erken.sum(0))
        for i, ad in enumerate(KOL):
            ok = t[..., i][t[..., i] > 0]
            print(ad, "üç doğru sayısı, medyan", len(ok), np.median(ok) if len(ok) else "-")
        print("ölüm", v[..., 0].sum(0), "doğru", d.sum(0), "B %", (100*d.mean(0)/N).round(3))
        idx = np.random.default_rng(50093).integers(len(d), size=(10000, len(d)))
        for i, j in ((13, 3), (13, 11), (13, 12), (13, 14)):
            print(KOL[i], "eksi", KOL[j], "ilk dört doğru / tüm doğru / ölüm / B doğru")
            for x in (-ilk.astype(int), -h.astype(int), v[..., 0], d):
                z = x[:, i]-x[:, j]
                print(z.sum(), np.percentile(z[idx].sum(1), [2.5, 97.5]))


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
    w = egit(a[:, :4], a[:, 4])
    for agirlik in w:
        agirlik.setflags(write=False)
    veriler = []
    for grup in TEST:
        veri = kos(grup, w)
        if args.kaydet:
            np.savez_compressed(f"005D_{grup}.npz", **veri)
        veriler.append(veri)
    rapor(veriler)
