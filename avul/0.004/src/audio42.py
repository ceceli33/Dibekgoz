"""Bağlarca ses ızgarası için iki katmanlı sabit rastgele evrişim."""
import numpy as np

__all__ = ["features"]

_HIDDEN = 24
_OUTPUT = 36
_DILATIONS = (1, 2, 4, 8, 16)
_DIM = 2 * _HIDDEN + len(_DILATIONS) * 3 * _OUTPUT


def _kernels():
    rng = np.random.default_rng(421702)

    def draw(channels, count):
        w = rng.standard_normal((5, channels, count))
        # Çekirdeklerin bir yarısı zaman boyunca sabit bileşeni bastırır.
        part = w[:, :, :count // 2]
        part -= part.mean(axis=0, keepdims=True)
        w = w.reshape(5 * channels, count)
        return (w / np.linalg.norm(w, axis=0)).astype(np.float32)

    return draw(3, _HIDDEN), draw(_HIDDEN, _OUTPUT)


_W1, _W2 = _kernels()


def _local(x):
    # Zaman ekseninde dairesel, bant ekseninde yansıtmalı uzatma.
    u = x - x.mean(axis=1, keepdims=True)
    u /= np.sqrt((u * u).mean(axis=(1, 2), keepdims=True) + 1e-8)
    u = np.pad(u, ((0, 0), (0, 0), (1, 1)), mode="reflect")
    u = np.concatenate((u[:, -2:], u, u[:, :2]), axis=1)
    p = np.lib.stride_tricks.sliding_window_view(u, (5, 3), axis=(1, 2))
    h = p.reshape(-1, 15) @ _W1
    np.square(h, out=h)
    # Bantlar arasındaki komşulukları yalnız ilk evrişimden sonra özetle.
    return np.sqrt(h.reshape(len(x), 128, 8, _HIDDEN).mean(axis=2))


def _block(x):
    h = _local(x)
    mean = h.mean(axis=1)
    h -= mean[:, None, :]
    rms = np.sqrt((h * h).mean(axis=1) + 1e-8)
    h /= rms[:, None, :]
    out = [mean, rms]
    # Aynı ikinci katmanı her ölçekte uygula. Ara zaman adımlarını koru.
    for d in _DILATIONS:
        p = np.concatenate([np.roll(h, j * d, axis=1) for j in range(-2, 3)], axis=2)
        z = (p.reshape(-1, 5 * _HIDDEN) @ _W2).reshape(len(x), 128, _OUTPUT)
        power = z * z
        out.append(np.sqrt(power.mean(axis=1)))
        z /= np.sqrt(1 + power)
        out.append(z.mean(axis=1))
        out.append((z * z).mean(axis=1))
    return np.concatenate(out, axis=1)


def features(x):
    """ses4.unpack çıktısından her kayıt için bağımsız 588 float32 değer üret."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 3 or x.shape[1:] != (128, 8):
        raise ValueError("Girdi (N, 128, 8) biçiminde olmalı.")
    y = np.empty((len(x), _DIM), dtype=np.float32)
    for start in range(0, len(x), 64):
        rows = slice(start, start + 64)
        y[rows] = _block(x[rows])
    return y
