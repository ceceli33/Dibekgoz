"""Işık ve gradyan dokusu için öğrenmesiz Fourier gösterimi."""
import numpy as np


# Gerçek girişte eşlenik çiftlerin tek üyesi yeterli.
_y, _x = np.indices((16, 16))
_keep = (_y * 16 + _x) < ((-_y) % 16 * 16 + (-_x) % 16)
_self = (_y * 16 + _x) == ((-_y) % 16 * 16 + (-_x) % 16)
_keep |= _self
_keep[0, 0] = False
_weight = np.sqrt(np.where(_self[_keep], 1., 2.))
_radius2 = (np.minimum(_y, 16 - _y)**2 + np.minimum(_x, 16 - _x)**2)[_keep]
_order = np.argsort(_radius2)
_first = np.unique(_radius2[_order], return_index=True)[1]
_width = len(_order) + len(_first)


def _spectrum(a, dest):
    f = np.abs(np.fft.fft2(a, axes=(-2, -1))[:, _keep]) * _weight
    norm = np.linalg.norm(f, axis=1, keepdims=True)
    np.divide(f, norm, out=f, where=norm != 0)
    dest[:, :len(_order)] = f
    dest[:, len(_order):] = np.sqrt(np.add.reduceat(f[:, _order]**2, _first, axis=1))


def features(img):
    """[N,16,16] parlaklık haritasını kare başına bağımsız işler."""
    img = np.asarray(img)
    if img.ndim != 3 or img.shape[1:] != (16, 16):
        raise ValueError("Girdi boyutu (N, 16, 16) olmalı.")
    out = np.empty((len(img), 2 * _width), dtype=np.float32)
    for i in range(0, len(img), 256):
        a = img[i:i+256].astype(np.float64, copy=False)
        block = out[i:i+len(a)]
        _spectrum(a, block[:, :_width])
        grad = np.hypot(np.roll(a, -1, axis=1) - a, np.roll(a, -1, axis=2) - a)
        _spectrum(grad, block[:, _width:])
    return out
