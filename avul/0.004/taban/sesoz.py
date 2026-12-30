"""AVUL 0.004. Sabit, zaman ekseninde evrişimli rastgele özellikler."""
import numpy as np

__all__ = ["features"]
_WIDTHS = (3, 5, 9)
_FILTERS = 112


def _bank():
    rng = np.random.default_rng(140073)
    bank = []
    for k in _WIDTHS:
        w = rng.standard_normal((4 * k, _FILTERS))
        w *= rng.uniform(0.5, 2.0, _FILTERS) / np.linalg.norm(w, axis=0)
        b = rng.normal(0.0, 0.45, _FILTERS)
        bank.append((k, w.astype(np.float32), b.astype(np.float32)))
    return tuple(bank)


_BANK = _bank()


def _normalize(x, axes):
    z = x - x.mean(axis=axes, keepdims=True)
    return z / np.sqrt((z * z).mean(axis=axes, keepdims=True) + 1e-8)


def _texture(x):
    # Aynı noktasal dönüşümler her bantta paylaşılır.
    z = _normalize(x, (1, 2))
    t = np.tanh(z)
    p = np.stack([a.mean(axis=2) for a in (z, z * z, t, t * t)], axis=2)
    return _normalize(p, (1,))


def features(x):
    """[N,128,8] QHM etkinliğinden her kayıt için 672 float32 değer üret."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 3 or x.shape[1:] != (128, 8):
        raise ValueError("Girdi biçimi [N,128,8] olmalı.")
    y = np.empty((len(x), len(_BANK), 2, _FILTERS), dtype=np.float32)
    for i in range(0, len(x), 128):
        p = _texture(x[i:i + 128])
        # Dairesel uzatma, küçük zaman kaymalarında sınır etkisini önler.
        ext = np.concatenate((p, p[:, :max(_WIDTHS) - 1]), axis=1)
        for j, (k, w, b) in enumerate(_BANK):
            patches = np.concatenate([ext[:, d:d + 128] for d in range(k)], axis=2)
            a = patches @ w
            a += b
            np.tanh(a, out=a)
            y[i:i + len(p), j, 0] = a.mean(axis=1)
            np.square(a, out=a)
            y[i:i + len(p), j, 1] = a.mean(axis=1)
    return y.reshape(len(x), len(_BANK) * 2 * _FILTERS)
