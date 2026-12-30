"""Göreli ışık kareleri için sabit, çok ölçekli rastgele evrişimler."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _banka():
    w = np.random.default_rng(32012).standard_normal((25, 32))
    w -= w.mean(axis=0)
    w /= np.linalg.norm(w, axis=0)
    return w.astype(np.float32)


_W = _banka()
_ADIM = (1, 2, 3, 4)


def _ozet(z):
    """Konum eksenini ortala, toplama hatasını çift duyarlıkta tut."""
    mutlak = np.abs(z).mean(axis=1, dtype=np.float64)
    rms = np.sqrt(np.mean(z*z, axis=1, dtype=np.float64))
    np.tanh(z, out=z)
    tek = z.mean(axis=1, dtype=np.float64)
    cift = np.abs(z).mean(axis=1, dtype=np.float64)
    return np.concatenate((mutlak, rms, tek, cift), axis=1)


def features(x):
    """[N,32,32] görüntülerden [N,640] float32 doku vektörleri çıkar."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 3 or x.shape[1:] != (32, 32):
        raise ValueError("Girdi boyutu (N, 32, 32) olmalı.")
    out = np.empty((len(x), 640), dtype=np.float32)
    for i in range(0, len(x), 32):
        a = x[i:i+32].astype(np.float64)
        a -= a.mean(axis=(1, 2), keepdims=True)
        s = np.sqrt(np.mean(a*a, axis=(1, 2), keepdims=True))
        np.divide(a, s, out=a, where=s != 0)
        a = a.astype(np.float32)
        b = out[i:i+len(a)]
        # Aynı süzgeçleri farklı örnekleme aralıklarında uygula.
        for j, d in enumerate(_ADIM):
            pad = 2*d
            img = np.pad(a, ((0, 0), (pad, pad), (pad, pad)), mode="wrap")
            p = sliding_window_view(img, (4*d+1, 4*d+1), axis=(1, 2))
            p = np.ascontiguousarray(p[..., ::d, ::d]).reshape(len(a), 1024, 25)
            z = p @ _W
            b[:, j*128:(j+1)*128] = _ozet(z)
        # Ortak özet için her ölçekte toplam yanıt büyüklüğünü dengele.
        u = b[:, :512].reshape(len(a), 4, 4, 32).astype(np.float64)
        norm = np.linalg.norm(u, axis=(2, 3), keepdims=True)
        np.divide(u, norm, out=u, where=norm != 0)
        b[:, 512:] = u.mean(axis=1).reshape(len(a), 128)
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    x = rng.standard_normal((35, 32, 32), dtype=np.float32)
    y = features(x)
    assert y.shape == (35, 640) and y.dtype == np.float32
    assert np.isfinite(y).all() and features(x[:0]).shape == (0, 640)
    assert not features(np.ones_like(x[:1])).any()
    np.testing.assert_array_equal(features(x[-1:]), y[-1:])
    np.testing.assert_allclose(features(np.roll(x, (5, -7), (1, 2))), y, atol=1e-6)
    np.testing.assert_allclose(features(2*x+1), y, atol=1e-6)
    print("Doku testi geçti.")
