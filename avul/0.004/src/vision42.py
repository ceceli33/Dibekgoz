"""Göreli ışık için kontrasttan bağımsız, iki katmanlı yerel doku kodu."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _banka():
    rng = np.random.default_rng(42001)

    def taban():
        # Her 3×3 yamada sabit ışık eksenine dik sekiz rastgele yön.
        w = rng.standard_normal((9, 9))
        w[:, 0] = 1.
        return np.linalg.qr(w)[0][:, 1:]

    w = np.column_stack([taban() for _ in range(3)])
    v = np.linalg.qr(rng.standard_normal((48, 48)))[0]
    e = np.eye(32)
    b = (np.roll(e, 1, 0) + 2*e + np.roll(e, -1, 0)) / 4
    olcekler = tuple((d, np.linalg.matrix_power(b, k).astype('f'))
                     for d, k in ((1, 0), (2, 1), (3, 3), (4, 6), (6, 12)))
    return w.T.astype('f'), v.T.astype('f'), olcekler


_W, _V, _OLCEKLER = _banka()


def _ort(z):
    """Kanal × (kare · konum) dizisini kare × kanala indirge."""
    return z.reshape(len(z), -1, 1024).mean(axis=-1, dtype=np.float64).T


def _yerel(x, d, b):
    """Örnekleme aralığı arttıkça önce yumuşat. Konum sayısını koru."""
    y = x if d == 1 else b @ x @ b.T
    y = np.pad(y, ((0, 0), (d, d), (d, d)), mode='wrap')
    win = sliding_window_view(y, (2*d+1, 2*d+1), axis=(1, 2))
    p = np.ascontiguousarray(win[..., ::d, ::d].transpose(3, 4, 0, 1, 2))
    p = p.reshape(9, -1)
    p -= p.mean(axis=0)
    # Yerel RMS normalizasyonunda taban, karenin standart sapmasına göre.
    s = np.sqrt((p*p).mean(axis=0) + .125**2)
    z = _W @ p
    ham = _ort(np.abs(z))
    z /= s
    np.tanh(z, out=z)
    return z, ham


def _ozet(x):
    x = x.astype(np.float64)
    x -= x.mean(axis=(1, 2), keepdims=True)
    s = np.sqrt((x*x).mean(axis=(1, 2), keepdims=True))
    np.divide(x, s, out=x, where=s != 0)
    x = x.astype(np.float32)
    onceki = None
    tek, cift = [], []
    for d, b in _OLCEKLER:
        z, ham = _yerel(x, d, b)
        a = np.abs(z)
        tek.extend((ham, _ort(a)))
        if onceki is None:
            tepe = a
        else:
            # Komşu ölçekleri işaretli olarak karıştır. İşareti ters çevirmek
            # ne son mutlak değeri ne de iki yanıtın çarpımını değiştirir.
            h = _V @ np.concatenate((onceki, z), axis=0)
            np.tanh(h, out=h)
            np.abs(h, out=h)
            cift.extend((_ort(h), _ort(onceki*z)))
            np.maximum(tepe, a, out=tepe)
        onceki = z
    ortak = [_ort(tepe), np.sqrt(_ort(tepe*tepe))]
    return np.column_stack(tek + cift + ortak)


def features(x):
    """(N, 32, 32) göreli ışık dizisini (N, 576) float32 matrise dönüştür."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 3 or x.shape[1:] != (32, 32):
        raise ValueError("Girdi boyutu (N, 32, 32) olmalı.")
    out = np.empty((len(x), 576), dtype=np.float32)
    for i in range(0, len(x), 4):
        out[i:i+4] = _ozet(x[i:i+4])
    return out
