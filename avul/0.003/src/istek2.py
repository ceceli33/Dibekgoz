"""Ek gözlemin yararını kestirmek için ilk okumanın satır bazlı özellikleri."""
import numpy as np


def _norm(a):
    return np.sqrt(np.sum(a*a, axis=-1))


def _stats(a, mask):
    """Son eksende yalnız görünür değerlerin ortalama, sapma ve uçları."""
    count = mask.sum(-1).clip(min=1).astype('f')
    mean = np.where(mask, a, 0).sum(-1) / count
    dev = np.sqrt(np.where(mask, (a - mean[..., None])**2, 0).sum(-1) / count)
    lo = np.where(mask, a, np.inf).min(-1)
    hi = np.where(mask, a, -np.inf).max(-1)
    return mean, dev, np.where(lo <= hi, lo, 0), np.where(lo <= hi, hi, 0)


def features(x, y, cache):
    """uzay.forward'ın aynı okumasından [N,136] float32 üretir."""
    _, _, _, graph, f, h, d, near, r = cache
    n, t, width = x.shape
    xn, yn = _norm(x), _norm(y)
    live = xn > 0
    unit = y / np.maximum(yn[:, None], 1e-8)
    sim = (x * unit[:, None]).sum(-1) / np.maximum(xn, 1e-8)
    parts = [y, yn, h, *_stats(sim, live), *_stats(xn, live)]

    # Ham benzerlikleri ve öğrenilmiş grafı her yönsüz kenar için bir kez oku.
    i, j = np.triu_indices(t, 1)
    valid = live[:, i] & live[:, j]
    diag_i, diag_j = np.triu_indices(t)
    raw = f[:, :len(diag_i)][:, diag_i != diag_j]
    cos = raw / np.maximum(xn[:, i]*xn[:, j], 1e-8)
    parts.extend(_stats(cos, valid))
    parts.extend(_stats(graph[:, :, i, j], valid[:, None]))

    # Her uzaydaki okuma kuvvetini ve ilk tahminle uyumunu ölç.
    reads = r.reshape(n, graph.shape[1], width)
    rn = _norm(reads)
    parts.extend([rn, (reads * unit[:, None]).sum(-1) / np.maximum(rn, 1e-8)])
    for v in (d[:, :, 0], near[:, :, 0]):
        z = np.where(live[:, None], v, 0)
        strength = _norm(z)
        parts.extend([strength, np.abs(z).max(-1) / np.maximum(strength, 1e-8)])
    return np.column_stack(parts).astype(np.float32, copy=False)
