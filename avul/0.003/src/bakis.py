"""Tam kart ve iki sabit bölge ızgarası için özgün Bağlarca paketleri."""
import numpy as np

import duyu


def paketler(img):
    """Tam kart, sonra 2×2 ve 4×4 ızgaralar satır sırasında. Çıktı (21, 28)."""
    kart = np.asarray(img)
    sonuc = [duyu.rgb(kart)]
    for n in (2, 4):
        for satir in np.split(kart, n, axis=0):
            for bolge in np.split(satir, n, axis=1):
                # Tam sayı oranında piksel tekrarı en yakın komşuya denktir.
                buyuk = bolge.repeat(n, axis=0).repeat(n, axis=1)
                sonuc.append(duyu.rgb(buyuk))
    return np.stack(sonuc)


def ac(pkt):
    """(..., 28) uint8 paketleri özgün açıcıyla (..., 24) float32 görsele aç."""
    x = np.frombuffer(pkt, dtype=np.uint8) if isinstance(pkt, bytes) else np.asarray(pkt)
    if x.dtype != np.uint8 or x.shape[-1:] != (28,):
        raise ValueError('Son eksende 28 baytlık uint8 paket bekleniyor.')
    boyut = (*x.shape[:-1], 24)
    if not x.size:
        return np.empty(boyut, dtype=np.float32)
    tam = duyu.k.t.b.a.o.d.duyu.decode_batch(x.reshape(-1, 28), 4)
    return tam[:, :24].reshape(boyut).copy()
