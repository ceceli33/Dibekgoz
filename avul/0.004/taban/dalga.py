"""AVUL 0.004 dış ses üreteci. Alıcıya yalnızca mono örnekler gider."""
from operator import index

import numpy as np

__all__ = ["draw"]
SR = 8000
_MIN = 144  # 18 ms
_T = np.arange(SR, dtype=np.float64) * (2 * np.pi / SR)
_RISE = np.sin((np.arange(24) + 0.5) * (np.pi / 48)) ** 2


def _partition(rng, total, k):
    """Tamsayı örneklerini kayıpsız ve simetrik biçimde bölüştür."""
    cuts = np.empty(k + 1, dtype=np.int64)
    cuts[0], cuts[-1] = 0, total
    cuts[1:-1] = np.sort(rng.integers(0, total + 1, size=k - 1))
    return np.diff(cuts)


def _schedule(rng, n, mode):
    if mode == 0:
        total = rng.integers(max(320, _MIN * n), 5761)
    elif mode == 1:
        total = 2880
    else:
        # Komşu adetlerin süre aralıkları örtüşür.
        total = 8 * (650 - 34 * (n - 1)) + rng.integers(-400, 401)
    lengths = _MIN + _partition(rng, total - _MIN * n, n)
    gaps = _MIN + _partition(rng, SR - total - (n + 1) * _MIN, n + 1)
    return lengths, gaps


def draw(n, seed, mode=0):
    """1–12 ses için 1 s, 8 kHz, (8000,) float32 dalga üret.

    0 geniş süre aralığı, 1 sabit toplam süre, 2 ters süre ilişkisi.
    """
    n, mode = index(n), index(mode)
    if not 1 <= n <= 12 or mode not in (0, 1, 2):
        raise ValueError("n 1–12, mode 0–2 aralığında olmalı")
    rng = np.random.default_rng(seed)
    lengths, gaps = _schedule(rng, n, mode)
    noise = rng.uniform(0.003, 0.055)
    x = rng.random(SR, dtype=np.float32)
    x *= 2 * noise
    x -= noise
    freq = rng.uniform(230, 1400, n)
    amp = rng.uniform(0.20, 0.85, n)
    phase = rng.uniform(0, 2 * np.pi, n)
    pos = 0
    for gap, length, f, a, p in zip(gaps, lengths, freq, amp, phase):
        pos += gap
        tone = a * np.sin(f * _T[:length] + p)
        tone[:24] *= _RISE
        tone[-24:] *= _RISE[::-1]
        x[pos:pos + length] += tone
        pos += length
    return x
