"""AVUL 0.004 REV2 ile önceki sürümün eşleştirilmiş öğrenci aralıkları."""
import numpy as np


def _puan(x):
    x = np.asarray(x)
    if x.shape != (2, 12, 10, 256) or x.dtype != np.bool_:
        raise ValueError("Her girdi (2, 12, 10, 256) biçiminde bool olmalı.")
    alan = x.mean(axis=-1)
    ikiz = (x[:, :, 2:, ::2] & x[:, :, 2:, 1::2]).mean(axis=-1)
    return np.concatenate((alan, ikiz), axis=-1)


def ci(a, b):
    """A, B ve AB için 0–1 oranları ve REV2 (a) eksi eski (b) farkları.

    Havuz, öğrenci, alan ve karar sırası iki sürümde aynı olmalı.
    Her öğrenci iki havuzda aynı sıradadır. 3–10. alanlarda ikizlerin
    iki kararı art arda gelir. Girdiler yalnız doğruluk göstergeleridir.
    """
    tohum = 40011
    secim = np.random.default_rng(tohum).integers(12, size=(10_000, 12))

    def ozet(x):
        # Sütunlar 10 alan, 8 ikiz oranı, ardından iki ayrı ortalama.
        ornek = x[secim].mean(axis=1)
        seri = np.vstack((x.mean(axis=0), ornek))
        seri = np.column_stack((seri, seri[:, :10].mean(axis=1),
                                seri[:, 10:].mean(axis=1)))
        alt, ust = np.percentile(seri[1:], [2.5, 97.5], axis=0)
        satir = [dict(oran=float(o), alt=float(l), ust=float(u))
                 for o, l, u in zip(seri[0], alt, ust)]
        return dict(alan=satir[:10], ortalama=satir[18],
                    ikiz=satir[10:18], ikiz_ortalama=satir[19])

    def karsilastir(x, y):
        # Çıkarma, öğrenci blokları yeniden örneklenmeden önce yapılır.
        return dict(rev2=ozet(x), eski=ozet(y), fark=ozet(x - y))

    x, y = _puan(a), _puan(b)
    return dict(A=karsilastir(x[0], y[0]), B=karsilastir(x[1], y[1]),
                AB=karsilastir(x.mean(axis=0), y.mean(axis=0)),
                tohum=tohum, tekrar=len(secim), ogrenci=12, guven=0.95)
