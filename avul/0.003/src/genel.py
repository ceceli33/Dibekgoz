"""Miktar aktarımı için dış tanı ortamı. Öğrenci yalnız çizimleri alır."""
import numpy as np


# kit/sayi.py içindeki iki eşlemenin birleşimi, büyük sayı önce.
_ESKI = frozenset({(3, 2), (3, 1), (4, 3), (4, 1), (5, 2), (7, 1)})
_YENI = np.array([(a, b) for a in range(2, 9) for b in range(1, a)
                  if a + b <= 8 and (a, b) not in _ESKI], dtype=np.int64)


def adet(r, n):
    """Üç örnek ve bir sorgu üretir. İkinci çıktı yalnız puanlayıcı içindir."""
    # Satır başına dört farklı sırasız çift, sonuncusu sorgu.
    sira = r.random((n, len(_YENI))).argsort(axis=1)[:, :4]
    cift = _YENI[sira]
    arti = r.integers(2, size=(n, 1)).astype(bool)
    a, b = cift[:, :, 0], cift[:, :, 1]
    sonuc = np.where(arti, a + b, a - b)
    ters = r.integers(2, size=(n, 4, 1)).astype(bool)
    girdi = np.where(ters, cift[:, :, ::-1], cift) + 15
    pano = np.full((n, 12), -1, dtype=np.int64)
    pano[:, 1:10:3] = girdi[:, :3, 0]
    pano[:, 2:10:3] = girdi[:, :3, 1]
    pano[:, 3:10:3] = sonuc[:, :3] + 15
    pano[:, 10:] = girdi[:, 3]
    return pano, sonuc[:, 3] + 15


if __name__ == "__main__":
    # Denetim için eğitim üretecinin iki eşlemesinin tüm girdilerini aç.
    from collections import Counter

    eski = {((y + z) // 2, abs(y - z) // 2)
            for m in ((5, 4, 7, 2, 1, 8, 3, 6), (7, 4, 5, 2, 3, 8, 1, 6))
            for y, z in enumerate(m, 1)}
    assert eski == _ESKI and len(_YENI) == 6
    p, y = adet(np.random.default_rng(3204), 12000)
    assert np.all(p[:, 0] == -1)
    assert np.all((p[:, 1:] >= 16) & (p[:, 1:] <= 23))
    assert np.all((y >= 16) & (y <= 23))
    x = np.column_stack((p[:, 1:], y)).reshape(-1, 4, 3) - 15
    a, b, c = x.transpose(2, 0, 1)
    arti = (a[:, -1:] + b[:, -1:] == c[:, -1:])
    assert np.array_equal(c, np.where(arti, a + b, abs(a - b)))
    kod = np.maximum(a, b) * 10 + np.minimum(a, b)
    assert np.all(np.diff(np.sort(kod, axis=1), axis=1) > 0)
    assert set(kod.ravel()) == {10 * u + v for u, v in _YENI}
    say = Counter(zip(kod[:, -1], arti.ravel()))
    assert len(say) == 12 and all(800 < k < 1200 for k in say.values())
    print('1–8', np.bincount(y - 15)[1:], 'toplam', arti.sum(), 'çift × işlem', min(say.values()), max(say.values()))
