"""Dış görsel ortam. Öğrencinin aldığı tek çıktı RGB pikselleridir."""
from functools import lru_cache
import operator

import numpy as np


def _siralar():
    # İç içe büyüyen elips, baklava, yuvarlak köşeli dörtgen ve dikdörtgen.
    # Merkezin kesirli kayması eşit uzaklıktaki piksellerin sırasını belirler.
    y, x = np.indices((65, 65), dtype=float).reshape(2, -1) - 32
    x, y = abs(x + .213), abs(y - .331)
    for oran in (.72, .86, 1., 1.16, 1.39):
        u, v = x / oran, y
        for d in (u*u + v*v, u + v, u**4 + v**4, np.maximum(u, v)):
            s = np.argsort(d + (u+v)*1e-7, kind="stable")[:1100]
            yield np.divmod(s, 65)


_SIRA = tuple(_siralar())


@lru_cache(maxsize=8192)
def _sekil(tip, alan):
    y, x = _SIRA[tip]
    y, x = y[:alan], x[:alan]
    y, x = y - y.min(), x - x.min()
    return int(y.max()) + 1, int(x.max()) + 1, y, x


def draw(n, seed, mode=0):
    """1–12 nesneli 80×80×3 uint8 RGB kare. Kipler serbest, eşit ve ters alan."""
    n = operator.index(n)
    if not 1 <= n <= 12 or mode not in (0, 1, 2):
        raise ValueError("n 1–12 arasında, mode 0, 1 veya 2 olmalı")
    rng = np.random.default_rng(seed)
    zemin = rng.integers(12, 49, 3, dtype=np.uint8)
    renk = rng.integers(125, 256, (n, 3), dtype=np.uint8)
    agirlik = rng.uniform(.55, 1.45, n)
    if mode == 0:
        alan = np.rint(agirlik * np.exp(rng.uniform(np.log(30), np.log(114))))
    else:
        toplam = 680 if mode == 1 else 1000 - 57*(n-1) + rng.integers(-25, 26)
        # Kümülatif yuvarlama toplamı tam olarak korur.
        alan = np.diff(np.rint(agirlik.cumsum() * (toplam / agirlik.sum())), prepend=0)
    tipler = rng.integers(len(_SIRA), size=n)
    sekiller = [_sekil(int(t), int(a)) for t, a in zip(tipler, sorted(alan, reverse=True))]
    resim = np.empty((80, 80, 3), np.uint8)
    dolu = np.empty((80, 80), bool)
    # Önce büyük şekilleri yerleştir. Sıkışınca ızgaraya geçmeden yeniden dene.
    for _ in range(32):
        resim[:] = zemin
        dolu.fill(False)
        aday = rng.random((n, 48, 2))
        for (h, w, yy, xx), boya, uv in zip(sekiller, renk, aday):
            for u, v in uv:
                y, x = 1 + int(u*(79-h)), 1 + int(v*(79-w))
                bolge = dolu[y-1:y+h+1, x-1:x+w+1]
                if not bolge.any():
                    dolu[y:y+h, x:x+w] = True
                    resim[y+yy, x+xx] = boya
                    break
            else:
                break
        else:
            return resim
    raise RuntimeError("Boş yer bulunamadı")
