"""Öteleme dayanımlı, sabit rastgele evrişimlerle yerel doku özeti."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _suzgecler():
    rng = np.random.default_rng(32012)
    for k in (3, 5, 7, 9):
        w = rng.standard_normal((k*k, 32))
        w -= w.mean(axis=0)
        w /= np.linalg.norm(w, axis=0)
        yield k, w.astype(np.float32)


_BANKA = tuple(_suzgecler())


def features(img):
    """[N,16,16] ışık haritalarından [N,512] float32 doku vektörü çıkar."""
    img = np.asarray(img, dtype=np.float32)
    if img.ndim != 3 or img.shape[1:] != (16, 16):
        raise ValueError("Girdi boyutu (N, 16, 16) olmalı.")
    out = np.empty((len(img), 512), dtype=np.float32)
    for i in range(0, len(img), 64):
        a = img[i:i+64]
        # Kontrastı her karede bağımsız ölçekle. Düz kareler sıfır kalır.
        a = a - a.mean(axis=(1, 2), dtype=np.float64, keepdims=True).astype(np.float32)
        rms = np.sqrt(np.mean(a*a, axis=(1, 2), keepdims=True, dtype=np.float64))
        a /= np.where(rms > 0, rms, 1)
        for j, (k, w) in enumerate(_BANKA):
            pad = k // 2
            x = np.pad(a, ((0, 0), (pad, pad), (pad, pad)), mode="wrap")
            p = sliding_window_view(x, (k, k), axis=(1, 2))
            z = np.ascontiguousarray(p).reshape(len(a), 256, k*k) @ w
            block = out[i:i+len(a), j*128:(j+1)*128]
            block[:, :32] = np.abs(z).mean(axis=1, dtype=np.float64)
            block[:, 32:64] = np.sqrt(np.mean(z*z, axis=1, dtype=np.float64))
            np.tanh(z, out=z)
            block[:, 64:96] = z.mean(axis=1, dtype=np.float64)
            block[:, 96:] = np.abs(z).mean(axis=1, dtype=np.float64)
    return out
