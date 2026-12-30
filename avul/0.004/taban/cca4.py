"""Eşzamanlı iki özellik dizisi için düzenlileştirilmiş kanonik korelasyon."""
import numpy as np


def _beyazlat(x, reg):
    # Sabit sütunlarda ortalama yuvarlaması yapay bir sinyal üretmesin.
    sabit = x.min(axis=0) == x.max(axis=0)
    mu = x.mean(axis=0)
    mu[sabit] = x[0, sabit]
    z = x - mu
    olcek = np.linalg.norm(z, axis=0) / np.sqrt(len(z) - 1)
    ters = np.divide(1., olcek, out=np.zeros_like(olcek), where=olcek > 0)
    z *= ters
    deger, yon = np.linalg.eigh((z.T @ z) / (len(z) - 1))
    # reg=0 iken tekil kovaryansın yalnızca ölçülebilir yönlerini kullan.
    esik = np.finfo(float).eps * len(deger) * deger[-1]
    etkin = deger > esik
    yon[:, ~etkin] = 0.
    yon[:, etkin] /= np.sqrt(deger[etkin] + reg)
    return mu, z @ yon, ters[:, None] * yon


def fit(x, y, d=16, reg=0.1):
    """Satır sırasıyla eşleşen iki eğitim matrisinden ortak d eksen öğren.

    reg her iki standartlaştırılmış kovaryansın köşegenine eklenir.
    Dönüşüm için gereken eğitim ölçekleri w0 ve w1 içine katılır.
    """
    x, y = (np.asarray(a, dtype=np.float64) for a in (x, y))
    if x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or len(x) < 2:
        raise ValueError("En az iki eşzamanlı satır içeren iki matris gerekli.")
    if not isinstance(d, (int, np.integer)) or not 1 <= d <= min(x.shape[1], y.shape[1]):
        raise ValueError("d pozitif olmalı ve iki girdi genişliğini de aşmamalı.")
    if not np.isfinite(reg) or reg < 0:
        raise ValueError("reg sonlu ve negatif olmayan bir sayı olmalı.")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Eğitim girdileri sonlu olmalı.")
    mu0, a, q0 = _beyazlat(x, reg)
    mu1, b, q1 = _beyazlat(y, reg)
    u, s, vt = np.linalg.svd((a.T @ b) / (len(a) - 1), full_matrices=False)
    w0, w1 = q0 @ u[:, :d], q1 @ vt[:d].T
    # Ortak sinyal içermeyen eksenlerin keyfi SVD yönlerini kaldır.
    bos = s[:d] <= np.finfo(float).eps * max(a.shape[1], b.shape[1]) * s[0]
    w0[:, bos] = 0.
    w1[:, bos] = 0.
    return dict(mu0=mu0, mu1=mu1, w0=w0, w1=w1, rho=s[:d].copy())


def transform(p, x, m):
    """m=0 ilk girdiyi, m=1 ikinci girdiyi ortak uzaya taşır."""
    if m not in (0, 1):
        raise ValueError("m yalnızca 0 veya 1 olabilir.")
    mu, w = p[f"mu{int(m)}"], p[f"w{int(m)}"]
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != len(mu) or not np.isfinite(x).all():
        raise ValueError("Girdi sonlu ve eğitimdeki genişlikle uyumlu olmalı.")
    z = (x - mu) @ w
    norm = np.linalg.norm(z, axis=1, keepdims=True)
    np.divide(z, norm, out=z, where=norm > 0)
    return z.astype(np.float32)


if __name__ == "__main__":
    rng = np.random.default_rng(4707)
    h = rng.normal(size=(2816, 16))

    def gorunum(k):
        x = h @ rng.normal(size=(16, k)) / 4
        x += rng.normal(scale=0.8, size=x.shape)
        x += rng.uniform(-5, 5, size=k)
        x[:, :8] = 0.1
        return x

    x, y = gorunum(640), gorunum(672)
    p = fit(x[:2304], y[:2304])
    a, b = transform(p, x[2304:], 0), transform(p, y[2304:], 1)
    for z in (a, b):
        assert z.shape == (512, 16) and z.dtype == np.float32
        np.testing.assert_allclose(np.linalg.norm(z, axis=1), 1, atol=1e-6)
    assert not p["w0"][:8].any() and not p["w1"][:8].any()
    ayni = (a*b).sum(axis=1).mean()
    kaymis = (a*np.roll(b, 1, axis=0)).sum(axis=1).mean()
    assert ayni > 0.9 and abs(kaymis) < 0.1
    c = np.full((32, 16), 0.1)
    assert not transform(fit(c, c, reg=0), c, 0).any()
    print(f"Ortalama kosinüs, eşleşen {ayni:.5f}, kaydırılmış {kaymis:.5f}.")
