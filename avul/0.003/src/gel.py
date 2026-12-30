"""İki SiLU katmanıyla sürekli vektör tahmini."""
import numpy as np


def _silu(a):
    s = 1.0 / (1.0 + np.exp(np.clip(-a, -80.0, 80.0)))
    return a * s, s


def _forward(p, x):
    w, b, v, c, u, d = p
    h, s = _silu(x @ w + b)
    k, t = _silu(h @ v + c)
    return k @ u + d, h, s, k, t


def predict(p, x):
    """Girdi satırı başına bir çıktı vektörü döndürür."""
    return _forward(p, np.asarray(x, dtype=np.float32))[0]


def fit(x, z, seed, steps=900):
    """Önceden ölçeklenmiş N×D ve N×E dizilerinden altı parametre öğrenir."""
    x, z = (np.asarray(a, dtype=np.float32) for a in (x, z))
    if x.ndim != 2 or z.ndim != 2 or len(x) != len(z) or not x.size or not z.size:
        raise ValueError("Girdi ve hedef eşit satır sayılı dolu matrisler olmalı.")
    rng = np.random.default_rng(seed)
    dims = (x.shape[1], 128, 128, z.shape[1])
    p = []
    for a, b, gain in zip(dims, dims[1:], (2., 2., 1.)):
        w = rng.standard_normal((a, b), dtype=np.float32)
        w *= (gain / a) ** .5
        p.extend((w, np.zeros(b, dtype=np.float32)))
    m = [np.zeros_like(w) for w in p]
    v = [np.zeros_like(w) for w in p]
    batch = np.random.default_rng(seed)
    for step in range(1, steps + 1):
        idx = batch.integers(len(x), size=128)
        a = x[idx]
        y, h, s, k, t = _forward(p, a)
        dy = (y - z[idx]) / y.size
        dk = (dy @ p[4].T) * (t + k * (1. - t))
        dh = (dk @ p[2].T) * (s + h * (1. - s))
        grad = (a.T @ dh, dh.sum(0), h.T @ dk, dk.sum(0), k.T @ dy, dy.sum(0))

        lr = .003 if step <= .8 * steps else .0012
        corr = (1. - .999 ** step) ** .5
        rate = lr * corr / (1. - .9 ** step)
        for w, first, second, g in zip(p, m, v, grad):
            first *= .9
            first += .1 * g
            second *= .999
            second += .001 * g * g
            w -= rate * first / (np.sqrt(second) + 1e-8 * corr)
    return p
