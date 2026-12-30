"""Tek havuzun ana sınavlarını yalnız ham şıklardan yeniden sayar."""
import numpy as np


def say(path):
    """Yüzdeler raporlama içindir. Kararlar tamsayılarla verilir."""
    with np.load(path, allow_pickle=False) as veri:
        if veri.files.count("ana") != 1:
            raise ValueError("Havuzda tam bir tane 'ana' dizisi olmalı.")
        ana = veri["ana"]
    if ana.shape != (12, 10, 256, 2) or ana.dtype != np.int8:
        raise ValueError("'ana' dizisi (12, 10, 256, 2) biçiminde int8 olmalı.")
    dogru, yanit = ana[..., 0], ana[..., 1]
    if dogru.min() < 0 or dogru.max() > 3:
        raise ValueError("Doğru şık 0–3 arasında olmalı.")
    if yanit.min() < -1 or yanit.max() > 3:
        raise ValueError("Yanıt -1–3 arasında olmalı.")

    esikler = (90, 90, 90, 90, 80, 80, 85, 80, 85, 80)
    payda = 12 * 256
    # -1 hiçbir doğru şıkla eşleşmez ve paydadan düşülmez.
    adet = np.count_nonzero(dogru == yanit, axis=(0, 2)).tolist()
    alan = [100 * n >= payda * e for n, e in zip(adet, esikler)]
    toplam = sum(adet)
    return dict(adet=adet, puan=[100 * n / payda for n in adet],
                gecis=all(alan) and 100 * toplam >= 85 * dogru.size,
                ortalama=100 * toplam / dogru.size, alan=alan)
