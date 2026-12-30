"""İlk okuma özelliklerinden ek gözlemin beklenen kosinüs kazancı."""
import numpy as np


def _basis(x, mean, scale, w):
    z = np.clip((x - mean) / scale, -5, 5)
    mixed = np.einsum("ij,jk->ik", z, w)
    return np.column_stack((z, z*z, np.cos(mixed)))


def fit(x, g, seed):
    """Eğitim satırlarından ölçekleri ve düzenlileştirilmiş katsayıları öğren."""
    x = np.asarray(x, dtype=np.float32)
    g = np.asarray(g, dtype=np.float64)
    if x.ndim != 2 or not len(x) or g.shape != (len(x),):
        raise ValueError("x [N,D] ve g [N] olmalı, N pozitif olmalı")
    mean = x.mean(0, dtype=np.float64).astype('f')
    scale = np.maximum(x.std(0, dtype=np.float64), 1e-6).astype('f')
    w = np.random.default_rng(seed).normal(0, 1 / np.sqrt(x.shape[1]),
                                            (x.shape[1], 64)).astype('f')
    h = _basis(x, mean, scale, w).astype(np.float64)
    center = h.mean(0)
    h -= center
    gram = h.T @ h
    gram.flat[::len(gram)+1] += max(1, .04 * len(x))
    coef = np.linalg.solve(gram, h.T @ (g - g.mean()))
    bias = np.array([g.mean() - center @ coef], dtype='f')
    return [mean, scale, w, coef.astype('f'), bias]


def predict(p, x):
    """Her satır için işaretli kazanç döndür. Bütçe seçimi dışarıdadır."""
    mean, scale, w, coef, bias = p
    h = _basis(np.asarray(x, dtype=np.float32), mean, scale, w)
    return np.einsum('ij,j->i', h, coef) + bias


if __name__ == '__main__':
    from time import perf_counter
    rng = np.random.default_rng(3208)
    x = rng.normal(size=(7000, 136)).astype('f')
    x[:, -1] = 1
    g = .1 * (x[:, 0]**2 - 1) - .04 * x[:, 1] + rng.normal(0, .05, len(x))
    start = perf_counter()
    p = fit(x[:6000], g[:6000], 3208)
    elapsed = perf_counter() - start
    y = predict(p, x[6000:])
    assert y.shape == (1000,) and np.isfinite(y).all()
    assert predict(p, x[:0]).shape == (0,)
    mse = np.mean((y - g[6000:])**2)
    base = np.mean((g[:6000].mean() - g[6000:])**2)
    assert mse < base / 2
    print(elapsed, mse, base, sum(a.nbytes for a in p))
