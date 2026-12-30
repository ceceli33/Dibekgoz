"""Bağlarca ses etkinlikleri üzerinde iki katmanlı Haar saçılımı."""
import numpy as np

__all__ = ["features"]
_SCALES = (1, 2, 4, 8, 16, 32)
_DCT = np.cos(np.pi / 8 * (np.arange(8)[:, None] + .5) * np.arange(1, 4)) / 4


def _rms(x):
    return np.sqrt((x * x).mean(axis=-1))


def _channels(x):
    # Frekans sırası kosinüs bileşenlerinde ve komşu bant farklarında korunur.
    m = x.mean(axis=-1)
    c = x - m[..., None]
    shape = np.stack((m, _rms(x), _rms(c), _rms(np.diff(x, axis=-1)),
                      np.cbrt((c * c * c).mean(axis=-1))), axis=-1)
    z = np.concatenate((shape, c @ _DCT), axis=-1)
    return np.ascontiguousarray(z.transpose(0, 2, 1))


def _haar(x):
    # Her konumda yan yana iki pencerenin ortalamaları. Alt örnekleme yok.
    for width in _SCALES:
        other = np.roll(x, -width, axis=-1)
        yield np.abs(x - other) * .5
        x = (x + other) * .5


def _block(x):
    z = _channels(x)
    mean = z.mean(axis=-1)
    u = z - mean[..., None]
    scale = _rms(u)
    out = [mean, scale, np.abs(u).mean(axis=-1), np.sqrt(_rms(u * u))]
    inv = 1 / np.sqrt(scale * scale + 1e-8)
    for i, mag in enumerate(_haar(u)):
        avg, rms = mag.mean(axis=-1), _rms(mag)
        out.extend((avg, rms, np.sqrt(_rms(mag * mag)), avg * inv, rms * inv))
        # İkinci katman daha geniş pencerelerde genliğin değişimini ölçer.
        if i + 1 < len(_SCALES):
            for j, mod in enumerate(_haar(mag)):
                if j > i:
                    out.append(mod.mean(axis=-1) * inv)
    return np.concatenate(out, axis=1)


def features(x):
    """(N, 128, 8) girişten her kayıt için bağımsız 392 float32 değer üret."""
    x = np.asarray(x)
    if x.ndim != 3 or x.shape[1:] != (128, 8):
        raise ValueError("Girdi (N, 128, 8) biçiminde olmalı.")
    y = np.empty((len(x), 392), dtype=np.float32)
    for start in range(0, len(x), 128):
        rows = slice(start, start + 128)
        y[rows] = _block(x[rows].astype(np.float64, copy=False))
    return y
