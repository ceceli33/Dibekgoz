"""REV2 için öğrenci bazında bağımsız isabet ve talep sayımı."""
import numpy as np


def say(arr):
    """12 öğrencinin sekiz alandaki kayıtlarını 0 ile 1 arasında özetle."""
    if not isinstance(arr, np.ndarray) or arr.dtype != np.bool_:
        raise TypeError("Kayıtlar bool türünde bir NumPy dizisi olmalı.")
    if arr.shape != (12, 8, 4, 256):
        raise ValueError("Beklenen boyut (12, 8, 4, 256).")
    sabit = arr[:, :7]
    if not np.all(sabit == sabit[:, :, :1]):
        raise ValueError("İlk yedi alandaki dört isabet kaydı eşleşmiyor.")
    ilk, son, talep, acik = arr[:, 7].transpose(1, 0, 2)
    if not np.array_equal(son, np.where(talep, acik, ilk)):
        raise ValueError("Son isabet talep kararıyla tutarsız.")

    alan = sabit[:, :, 0].mean(axis=(0, 2)).tolist()
    hata = (~ilk).sum(axis=1)
    duzelen = (~ilk & son).sum(axis=1)
    alan.append(float((duzelen / np.maximum(hata, 1)).mean()))

    # Her öğrenci aynı sayıda soruyu eşit olasılıkla seçseydi.
    p = talep.mean(axis=1)
    rast = (1 - p) * ilk.mean(axis=1) + p * acik.mean(axis=1)
    return dict(alan=alan, talep=float(p.mean()), rast=float(rast.mean()),
                son=float(son.mean()))
