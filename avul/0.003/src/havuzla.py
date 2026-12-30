"""Sabit rastgele Fourier özniteliklerinin çok ölçekli özeti."""
import numpy as np


def _taban():
    rng = np.random.default_rng(32006)
    w = rng.standard_normal((24, 96)) / np.sqrt(24)
    w *= np.exp2(rng.uniform(-1, 2, 96))
    faz = rng.uniform(-np.pi, np.pi, 96)
    return w.astype(np.float32), faz.astype(np.float32)


_W, _FAZ = _taban()


def features(x):
    """[N, 21, 24] açık paketleri satır başına 576 float32 değere dönüştür."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 3 or x.shape[1:] != (21, 24):
        raise ValueError("Girdi boyutu (N, 21, 24) olmalı.")
    out = np.empty((len(x), 576), np.float32)
    for i in range(0, len(x), 256):
        a = np.ascontiguousarray(x[i:i + 256])
        z = a @ _W
        # İkinci yarıda her bölgenin kendi genlik ölçeğini kaldır.
        rms = np.sqrt(np.mean(a * a, axis=-1, keepdims=True))
        z[..., 48:] /= np.where(rms > 0, rms, 1)
        z += _FAZ
        np.cos(z, out=z)
        z -= np.cos(_FAZ)
        parcalar = [z[:, 0]]
        for grup in (z[:, 1:5], z[:, 5:]):
            parcalar.append(grup.mean(axis=1, dtype=np.float64))
            parcalar.append(grup.std(axis=1, dtype=np.float64))
        parcalar.append(z.max(axis=1))
        out[i:i + len(a)] = np.concatenate(parcalar, axis=1)
    return out
