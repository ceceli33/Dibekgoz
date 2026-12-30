"""Eşzamanlı iki görünüm için ikinci derece polinom ve düzenli CCA."""
import math

import numpy as np


def _pca(z, k, rng):
    """Standartlaştırılmış girdide en çok k temel bileşen bul."""
    n, p = z.shape
    if p > k + 32:
        # Rastgele altuzay ve bir kuvvet yinelemesi. Büyük p×p matris gerekmez.
        a = z @ rng.standard_normal((p, k + 32))
        q, _ = np.linalg.qr(z.T @ a, mode="reduced")
        h = z @ q
    else:
        q, h = None, z
    lam, v = np.linalg.eigh(h.T @ h / (n - 1))
    # Sabit görünümde sıfır taşıyan tek sütun, çıktı boyutunu korur.
    r = min(k, max(1, np.count_nonzero(lam > lam[-1] * max(n, p) * np.finfo(float).eps)))
    v = v[:, -r:][:, ::-1]
    if q is not None:
        v = q @ v
    # Güçsüz bileşenlerin gürültüsünü büyütme.
    return v / np.sqrt(np.maximum(1., lam[-r:][::-1]))


def _features(x, rng):
    n, p = x.shape
    mu = x.mean(axis=0)
    fixed = x.min(axis=0) == x.max(axis=0)
    mu[fixed] = x[0, fixed]
    z = x - mu
    scale = np.linalg.norm(z, axis=0) / math.sqrt(n - 1)
    inv = np.divide(1., scale, out=np.zeros_like(scale), where=scale > 0.)
    z *= inv
    k = min(p, n - 1, max(4, n // 16), 192)
    v = _pca(z, k, rng)
    a = z @ v
    # Küçük örneklemlerde çarpım sayısını sınırlayarak ezberi azalt.
    t = min(a.shape[1], 20, max(2, math.isqrt(n // 8)))
    i, j = np.triu_indices(t)
    b = a[:, i] * a[:, j]
    center = b.mean(axis=0)
    b -= center
    return np.column_stack((a, b)), (mu, inv[:, None] * v, t, center)


def _whiten(a, reg):
    lam, v = np.linalg.eigh((a.T @ a) / (len(a) - 1))
    active = lam > np.finfo(float).eps * max(a.shape) * lam[-1]
    return v[:, active] / np.sqrt(lam[active] + reg)


def _pack(model, m, a, info, w):
    mu, v, t, center = info
    std = (a @ w).std(axis=0)
    w = np.divide(w, std, out=np.zeros_like(w), where=std > 0.)
    # Doğrusal ağırlıkları girdiye geri taşı. Çıkarımda sadece çarpımların
    # kullandığı temel bileşenler gerekir.
    lin, quad = w[:v.shape[1]], w[v.shape[1]:]
    model[f"mu{m}"] = mu
    model[f"w{m}"] = v @ lin
    model[f"v{m}"] = v[:, :t].copy()
    model[f"q{m}"] = quad.copy()
    model[f"c{m}"] = center @ quad


def fit(x, y, d=2, reg=.1, seed=1):
    """İki eğitim görünümünün satır eşleşmelerinden ortak eksenler öğren.

    reg her iki özellik kovaryansının köşegenine eklenir. rho düzenli
    kanonik korelasyonları saklar. Ortak yönü bulunmayan eksenler sıfır kalır.
    """
    x, y = (np.asarray(a, dtype=np.float64) for a in (x, y))
    if (x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or len(x) < 2
            or not x.shape[1] or not y.shape[1]):
        raise ValueError("İki matrisin en az iki eşzamanlı satırı ve birer sütunu olmalı.")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Eğitim girdileri sonlu olmalı.")
    if not isinstance(d, (int, np.integer)) or d not in (1, 2):
        raise ValueError("d yalnızca 1 veya 2 olabilir.")
    if not np.isfinite(reg) or reg < 0:
        raise ValueError("reg sonlu ve negatif olmayan bir sayı olmalı.")
    rng = np.random.default_rng(seed)
    a, info0 = _features(x, rng)
    b, info1 = _features(y, rng)
    p, q = _whiten(a, reg), _whiten(b, reg)
    cross = a.T @ b / (len(a) - 1)
    u, s, vt = np.linalg.svd(p.T @ cross @ q, full_matrices=False)
    r = min(d, np.count_nonzero(s > np.finfo(float).eps * max(cross.shape)))
    rho = np.zeros(d)
    rho[:r] = s[:r]
    model = dict(rho=rho)
    for m, (f, info, basis, axes) in enumerate(((a, info0, p, u), (b, info1, q, vt.T))):
        w = np.zeros((len(basis), d))
        w[:, :r] = basis @ axes[:, :r]
        _pack(model, m, f, info, w)
    return model


def transform(p, x, m):
    """Sürekli eksenleri kendi eğitim standart sapmaları cinsinden döndür."""
    if m not in (0, 1):
        raise ValueError("m yalnızca 0 veya 1 olabilir.")
    m = int(m)
    x = np.asarray(x, dtype=np.float64)
    mu = p[f"mu{m}"]
    if x.ndim != 2 or x.shape[1] != len(mu) or not np.isfinite(x).all():
        raise ValueError("Girdi sonlu ve eğitimdeki genişlikle uyumlu olmalı.")
    z = x - mu
    h = z @ p[f"v{m}"]
    i, j = np.triu_indices(h.shape[1])
    a = z @ p[f"w{m}"] + (h[:, i] * h[:, j]) @ p[f"q{m}"] - p[f"c{m}"]
    return a.astype(np.float32)
