"""004K · Besin arama, açlık ve deneyimden öğrenme. Python ve NumPy."""
import argparse
import numpy as np
import DIBEKGOZ_004J as j

AD = ("bekle", "her fırsat", "açlık", "yalnız öğrenme", "birlikte", "deneyimsiz",
      "işaret ters", "tok geçmiş")
DUNYA = ("aynı", "ters", "bağımsız")


def besin(grup):
    # Yalnız ortam bilir. İki kaynaktan biri %15, diğeri %75 saldırı riski taşır.
    # Eşleme başlangıç başına rastgele, iki bölüm boyunca sabit.
    rng = np.random.default_rng(7700000+grup)
    guvenli = rng.integers(2, size=64)
    isaret = rng.integers(2, size=(1024, 64))
    firsat = rng.random((1024, 64)) < 1/3
    kotu = isaret != guvenli
    saldiri = rng.random((1024, 64)) < np.where(kotu, .75, .15)
    merak = rng.random((1024, 64)) < 1/16
    return isaret, firsat, kotu, saldiri, merak


def sec(stok, risk, merak):
    # Karar yalnız mevcut stok, deneyimle tahmin ve ortak keşif parasını görür.
    ac = stok <= 12
    kabul = risk <= .5
    git = (ac & (kabul | (stok <= 4))) | merak[:, None]
    git[:, 0] = False
    git[:, 1] = True
    git[:, 2] = ac[:, 2] | merak
    git[:, 3] = kabul[:, 3] | merak
    return git


def dene(akim, arka, grup):
    su = akim[2][:, j.g.BAS:j.g.BAS+1024]
    isaret, firsat, kotu, saldiri, merak = besin(grup)
    n, k = len(su), len(AD)
    sat = np.arange(n)
    s = {}
    for ad in DUNYA:
        # 004J alarmı enerjiye bakmaz. Aynı su, savunma ve hasar dizisini
        # her kola uygula. Ölümü yeni birleşik enerji hesabıyla yeniden say.
        say = np.ones((n, k, 2))*2
        vur = np.ones((n, k, 2))
        for evre, son in enumerate(("B", "A")):
            d = arka[ad+"/"+son+"_akis"]
            assert d.shape == (n, 512, 4)
            # Testte eşit beden durumu. Sadece besin istatistikleri aktarılır.
            stok = np.full((n, k), 24)
            enerji = np.full_like(stok, 12)
            if evre:
                for x in (say, vur):
                    x[:, 6] = x[:, 4, ::-1]
                    assert (x[:, 5] == (2 if x is say else 1)).all()
                sabit = (say.copy(), vur.copy())
            y = []
            for i in range(512):
                t = i+512*evre
                z = isaret[t]
                risk = vur[sat, :, z]/say[sat, :, z]
                git = sec(stok, risk, merak[t]) & firsat[t, :, None]
                darbe = git & saldiri[t, :, None]
                yemek = git & ~darbe
                if not evre:
                    # 5 deneyimsiz kalır, 6 testte ters işaretli kopya olur.
                    ogren = git.copy()
                    ogren[:, [0, 1, 2, 5, 6]] = False
                    say[sat, :, z] += ogren
                    vur[sat, :, z] += ogren & darbe
                stok = np.minimum(24, stok-1+12*yemek)
                if not evre:
                    stok[:, 7] = 24  # dışarıdan beslenen kontrol, merak devam eder
                koru = d[:, i, 2] | d[:, i, 3]
                degisim = np.where(su[:, t], 1, -2)-koru-6*d[:, i, 1]
                enerji = np.minimum(12, enerji+degisim[:, None]-6*darbe)
                tukendi = enerji <= 0
                aclik = (stok <= 0) & ~tukendi
                olum = tukendi | aclik
                enerji[olum] = 12
                stok[olum] = 24
                y.append(np.stack((olum, tukendi, aclik, git, yemek, darbe,
                                   git & kotu[t, :, None]), -1))
            y = np.stack(y)
            assert np.array_equal(y[:, :, :, 0], y[:, :, :, 1] | y[:, :, :, 2])
            assert not (y[:, :, :, 1] & y[:, :, :, 2]).any()
            assert np.array_equal(y[:, :, :, 3], y[:, :, :, 4] | y[:, :, :, 5])
            assert not y[:, :, 0, 3].any()
            assert np.array_equal(y[:, :, 1, 3], firsat[evre*512:(evre+1)*512])
            s[ad+"/"+son] = np.stack((y[:64].sum(0), y[-64:].sum(0), y.sum(0)), 2)
            if evre:
                assert np.array_equal(say, sabit[0]) and np.array_equal(vur, sabit[1])
            else:
                secenek = (vur/say)
                iyi = (isaret[0] ^ kotu[0]).astype(int)
                s[ad+"/dogru"] = secenek[sat, :, iyi] < secenek[sat, :, 1-iyi]
                assert np.array_equal((say[:, 4]-2).sum(1), y[:, :, 4, 3].sum(0))
    return s


def rapor(s):
    print(AD, "ölüm, enerji, açlık, yaklaşma, yemek, saldırı, riskli kaynağa yaklaşma")
    for ad in DUNYA:
        print(ad, "düşük riskli kaynağı doğru sıralayan", s[ad+"/dogru"].sum(0).tolist())
        for son in ("B", "A"):
            y = s[ad+"/"+son]
            for i, pencere in enumerate(("ilk 64", "son 64", "512")):
                print(ad, son, pencere, y[:, :, i].sum(0).tolist())
        x = s[ad+"/A"][:, :, -1, 0]
        for j0 in (2, 3, 5, 6, 7):
            fark = x[:, 4]-x[:, j0]
            print(ad, "sınamada birlikte", AD[j0], "karşısında az/eşit/fazla",
                  (fark < 0).sum(), (fark == 0).sum(), (fark > 0).sum())


def kos(grup):
    akim = j.e.ortam(grup)
    arka = j.dene(akim, [0], akis=True)[0]
    return dene(akim, arka, grup)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grup", nargs="+", type=int, choices=range(25, 31), default=[28])
    gs = p.parse_args().grup
    if len(set(gs)) != len(gs) or len({(i-1)//3 for i in gs}) != 1:
        p.error("25–27 veya 28–30 panelinden farklı gruplar seçin.")
    veriler = [kos(i) for i in gs]
    print("Gruplar", gs)
    rapor({k: np.concatenate([v[k] for v in veriler]) for k in veriler[0]})
