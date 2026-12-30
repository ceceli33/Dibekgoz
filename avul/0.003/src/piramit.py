"""Açılmış paketlerden göreli ışık haritasını kaba düzeyden inceye kur."""
import numpy as np


def kat(x, k):
    """İlk 1, 5 veya 21 paketten sırasıyla 4×4, 8×8 veya 16×16 harita üret."""
    x = np.asarray(x, dtype=np.float32)
    if k not in (1, 5, 21):
        raise ValueError("Paket sayısı 1, 5 veya 21 olmalı.")
    if x.ndim != 3 or x.shape[1] < k or x.shape[2] != 24:
        raise ValueError("Her kart için en az k adet 24 değerli paket gerekli.")
    n = len(x)
    harita = x[:, 0, :16].reshape(n, 4, 4).copy()
    for ilk, m in ((1, 2), (5, 4)):
        if ilk >= k:
            break
        # Her alt bölge, önceki haritanın 2×2 hücresine karşılık gelir.
        taban = harita.reshape(n, m, 2, m, 2).mean(axis=(2, 4))
        fark = x[:, ilk:ilk + m*m, :16].reshape(n, m, m, 4, 4)
        bolge = fark + taban[..., None, None]
        harita = bolge.transpose(0, 1, 3, 2, 4).reshape(n, 4*m, 4*m)
    return harita
