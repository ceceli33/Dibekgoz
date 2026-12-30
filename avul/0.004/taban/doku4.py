"""Göreli ışıkta ölçeğe göre gradyan, eğrilik ve yönelim dokusu."""
import numpy as np


def _banka():
    # Bir adımda [1, 2, 1]/4 ile dairesel yumuşatma, eksen başına varyans 1/2.
    e = np.eye(32)
    b = (np.roll(e, 1, 0) + 2*e + np.roll(e, -1, 0)) / 4
    return tuple((np.linalg.matrix_power(b, k), np.sqrt(1+k/2))
                 for k in (0, 1, 2, 4, 8, 16))


_BANKA = _banka()


def _ozet(u):
    """Pozitif yanıtların şiddeti, doygunluğu ve uzamsal yayılımı."""
    def ort(x):
        return x.mean(axis=(1, 2))

    p = ort(u)
    v = u*u
    q = ort(v)
    return (p, np.sqrt(q), ort(np.tanh(2*u)), ort(np.tanh(8*u)),
            p*p/(q + 1e-8), q*q/(ort(v*v) + 1e-12))


def _doku(x, b, s):
    z = b @ x @ b.T
    l, r = np.roll(z, 1, 2), np.roll(z, -1, 2)
    t, d = np.roll(z, 1, 1), np.roll(z, -1, 1)
    gx, gy = (r-l)*(s/2), (d-t)*(s/2)
    xx, yy = (l+r-2*z)*(s*s), (t+d-2*z)*(s*s)
    xy = (np.roll(gx, -1, 1) - np.roll(gx, 1, 1))*(s/2)

    # Hessian özdeğerleri. İki kutuptaki tepkileri ayrı tut.
    h = (xx+yy)/2
    a = np.sqrt(((xx-yy)/2)**2 + xy*xy)
    u, v = h-a, h+a
    yield np.abs(z)
    yield np.sqrt(gx*gx+gy*gy)
    yield np.abs(h)
    yield a
    for p in (u, v):
        yield np.maximum(p, 0.)
        yield np.maximum(-p, 0.)

    # Yerel yapı tensörünün ana eksenlerindeki gradyan enerjisi.
    m = _BANKA[1][0]
    w = m @ b
    e = w @ ((gx*gx+gy*gy)/2) @ w.T
    f = w @ ((gx*gx-gy*gy)/2) @ w.T
    g = w @ (gx*gy) @ w.T
    delta = np.sqrt(f*f+g*g)
    yield np.sqrt(e+delta)
    yield np.sqrt(np.maximum(e-delta, 0.))


def features(x):
    """(N,32,32) göreli ışık dizisini (N,360) float32 matrise dönüştür."""
    x = np.asarray(x)
    if x.ndim != 3 or x.shape[1:] != (32, 32):
        raise ValueError("Girdi boyutu (N, 32, 32) olmalı.")
    out = np.empty((len(x), 360), dtype=np.float32)
    for i in range(0, len(x), 32):
        z = x[i:i+32].astype(np.float64)
        z -= z.mean(axis=(1, 2), keepdims=True)
        out[i:i+len(z)] = np.column_stack([
            c for b, s in _BANKA for u in _doku(z, b, s) for c in _ozet(u)
        ])
    return out
