"""Tek eksendeki gözlemlerden etiketsiz yoğunluk merkezleri."""
import numpy as np


def _valleys(gaps, ratio):
    # Sıralı komşuların uzaklığı, yoğunluk düştüğünde büyür. İki yanda
    # da belirgin bir değişim gerektirerek kenar kuyruklarını dışla.
    low = gaps[0]
    peak = None
    for i, gap in enumerate(gaps):
        if peak is None:
            low = min(low, gap)
            if gap > ratio * low:
                peak = i
        elif gap > gaps[peak]:
            peak = i
        elif gaps[peak] > ratio * gap:
            yield peak + 1
            low, peak = gap, None


def fit(z):
    """Karıştırılmış, dolgusuz skaler gözlemleri alır. Merkezler artan sıradadır."""
    z = np.asarray(z, dtype=np.float64)
    if z.ndim != 1 or not z.size or not np.all(np.isfinite(z)):
        raise ValueError("Sonlu gözlemlerden oluşan dolu bir vektör gerekli.")
    x = np.sort(z)
    if x[0] == x[-1]:
        return x[:1]

    gaps = np.diff(x)
    # Tekrarlanan ölçümler arttığında aynı bağıl yumuşatma ölçeğini koru.
    distinct = 1 + np.count_nonzero(gaps)
    radius = max(1, round(x.size / (2 * np.sqrt(distinct))))
    width = 2 * radius + 1
    for _ in range(3):
        padded = np.pad(gaps, radius, mode="edge")
        sums = np.cumsum(np.r_[0.0, padded])
        gaps = (sums[width:] - sums[:-width]) / width

    # Az gözlemde daha belirgin bir yoğunluk farkı iste. Pencere yaklaşık
    # sqrt(distinct) bağımsız aralık içerir. Bu eşik sezgiseldir.
    ratio = max(1.5, 1.0 + 4.0 / distinct ** 0.25)
    intervals = np.split(x, list(_valleys(gaps, ratio)))
    return np.array([part.mean() for part in intervals])
