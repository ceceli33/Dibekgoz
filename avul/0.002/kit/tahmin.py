"""AVUL 0.002 karşılaştırma kolları. Çıktı t, t+1 duyumu için tahmindir."""
import numpy as np


def _girdi(obs):
    x = np.asarray(obs, dtype=np.float32)
    if x.ndim != 3 or x.shape[2] != 32 or x.shape[1] < 1:
        raise ValueError("Girdi biçimi N × T × 32, T en az 1 olmalı.")
    return x


def son(obs):
    """En güncel duyumun değişmeden devam edeceğini varsay."""
    return _girdi(obs).copy()


def cogunluk(obs):
    """Son üç gözlemden diğerleriyle toplam kosinüsü en yüksek olanı seç."""
    x = _girdi(obs)
    # İlk iki anda adaylar eşittir. Eşitlikte en yeni gözlem seçilir.
    out = x.copy()
    if x.shape[1] < 3:
        return out
    u = x.astype(np.float64)
    norm = np.linalg.norm(u, axis=-1, keepdims=True)
    u /= np.where(norm > 0.0, norm, 1.0)
    a, b, c = u[:, :-2], u[:, 1:-1], u[:, 2:]
    ab = np.einsum("ijk,ijk->ij", a, b)
    ac = np.einsum("ijk,ijk->ij", a, c)
    bc = np.einsum("ijk,ijk->ij", b, c)
    # Argmax ilk en büyük değeri seçer. Aday sırası yeniden eskiye.
    lag = np.argmax(np.stack((ac+bc, ab+bc, ab+ac), axis=-1), axis=-1)
    time = np.arange(2, x.shape[1])[None, :] - lag
    out[:, 2:] = x[np.arange(len(x))[:, None], time]
    return out


def hareketli(obs):
    """İlk duyumla başlayan ve her gözleme yarım pay veren üstel ortalama."""
    x = _girdi(obs)
    out = x.copy()
    for t in range(1, x.shape[1]):
        out[:, t] = 0.5 * out[:, t-1] + 0.5 * x[:, t]
    return out
