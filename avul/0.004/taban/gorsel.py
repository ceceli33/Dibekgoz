"""Bağlarca'nın 0.001 görsel kodunu dört sabit ölçekte uygular.

Kaynaklar: b2/kod/duyu2.py (convert, angles), bilsem/kod/bellek.py
(quant, dequant, encode), 0.003 bakis.py ve piramit.py.
"""
import numpy as np


_RGB = np.array([.299, .587, .114], np.float32)
# 80 pikseli iki kez yineleyip beşerli toplamakla aynı örtüşme ağırlıkları.
_W = np.eye(80, dtype='f').repeat(2, 0).reshape(32, 5, 80).sum(1)
_Y, _X = np.indices((80, 80))
_Z = (_X * 5. + 1j * _Y * 4.).ravel()
_KENAR = np.r_[0:80, 6320:6400, 80:6320:80, 159:6400-80:80]
_DUZEY = (1, 2, 4, 8)


def _acilar(w):
    """duyu2.angles ile aynı piksel sırası ve çift duyarlıklı işlemler."""
    bg = np.median(w[_KENAR].astype('d'))
    idx = np.flatnonzero(w.astype('d') != bg)
    if idx.size < 2:
        return -1.
    m = np.abs(w[idx].astype('d') - bg)
    z = _Z[idx]
    z -= np.sum(m*z) / m.sum()
    r = np.abs(z)
    unit = z / np.maximum(r, 1e-12)
    weights = m * r**4
    weights /= max(weights.sum(), 1e-18)
    a = unit.copy()
    out = []
    for _ in range(6):
        out.append(abs(weights @ a))
        a *= unit
    return (2*np.sqrt(out) - 1).astype('f')


def packets(img):
    """80×80 RGB → (85, 28) uint8. Her ölçekte soldan sağa, yukarıdan aşağıya."""
    kart = np.asarray(img, dtype='f')
    if kart.shape != (80, 80, 3):
        raise ValueError('80×80 RGB görüntü bekleniyor.')
    y = kart @ _RGB
    # Baytlık RGB için tüm ara toplamlar float32'de tam temsil edilir.
    toplam = _W @ kart.transpose(2, 0, 1).copy() @ _W.T
    f = np.empty((85, 24), dtype='f')
    f[:, 18:] = -1
    ilk = 85
    for n in reversed(_DUZEY):
        ilk -= n*n
        satir = f[ilk:ilk+n*n]
        b = toplam.reshape(3, n, 4, n, 4).transpose(1, 3, 2, 4, 0)
        b = b.reshape(n*n, 16, 3)
        olcek = (160 // (4*n))**2
        # duyu2, nokta çarpımını 4×4×3 blokta yapar. Son bit eşikleri etkiler.
        ort = np.ascontiguousarray(b / np.float32(olcek))
        lum = (ort.reshape(n*n, 4, 4, 3) @ _RGB).reshape(n*n, 16)
        satir[:, :16] = (lum - lum.mean(1, keepdims=True)) / 52
        m = b.sum(1) / np.float32(16 * olcek)
        satir[:, 16:18] = (m[:, ::2] - m[:, 1:2]) / 48
        if n > 1:
            toplam = toplam.reshape(3, 2*n, 2, 2*n, 2).sum((2, 4))

        # Tekdüze parlaklıkta açılar daima -1. Bu alanları büyütmeye gerek yok.
        d = 80 // n
        tiles = y.reshape(n, d, n, d).transpose(0, 2, 1, 3).reshape(n*n, d, d)
        aktif = np.flatnonzero(tiles.max((1, 2)) != tiles.min((1, 2)))
        genis = tiles[aktif].repeat(n, 1).repeat(n, 2)
        for i, t in zip(aktif, genis):
            satir[i, 18:] = _acilar(t.ravel())

    q = np.rint((np.clip(f, -1, 1) + 1) * 7.5).astype('u1')
    paket = np.full((85, 28), 136, dtype='u1')
    paket[:, :12] = (q[:, ::2] << 4) | q[:, 1::2]
    return paket


def map32(p):
    """(N, 85, 28) uint8 paketlerinden (N, 32, 32) float32 göreli ışık."""
    p = np.asarray(p)
    if p.dtype != np.uint8 or p.shape[1:] != (85, 28):
        raise ValueError('N×85×28 uint8 paket bekleniyor.')
    k = len(p)
    x = np.empty((k, 85, 16), dtype='f')
    x[..., ::2] = p[..., :8] >> 4
    x[..., 1::2] = p[..., :8] & 15
    x *= 2 / 15
    x -= 1
    h = x[:, 0].reshape(k, 4, 4)
    for ilk, n in ((1, 2), (5, 4), (21, 8)):
        taban = h.reshape(k, n, 2, n, 2).mean((2, 4))
        fark = x[:, ilk:ilk+n*n].reshape(k, n, n, 4, 4)
        b = fark + taban[..., None, None]
        h = b.transpose(0, 1, 3, 2, 4).reshape(k, 4*n, 4*n)
    return h
