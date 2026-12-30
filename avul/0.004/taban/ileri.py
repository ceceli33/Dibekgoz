"""Gözlemlerden gelecek gözlemin yönünü öğrenen iki gizli katmanlı ağ."""
import numpy as np


def _silu(a):
    s = 1. / (1. + np.exp(np.clip(-a, -80., 80.)))
    return a * s, s


def _forward(p, x):
    h, s = _silu(x @ p["w1"] + p["b1"])
    k, t = _silu(h @ p["w2"] + p["b2"])
    return k @ p["w3"] + p["b3"], h, s, k, t


def predict(p, x):
    """N×D gözlem için N×d boyutlu float32 birim vektörleri döndür."""
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 2 or x.shape[1] != len(p["mu"]) or not np.isfinite(x).all():
        raise ValueError("Gözlemler sonlu ve eğitimdeki genişlikle uyumlu olmalı.")
    y = _forward(p, (x - p["mu"]) * p["scale"])[0]
    norm = np.linalg.norm(y.astype(np.float64), axis=1, keepdims=True)
    np.divide(y, norm, out=y, where=norm > 0)
    # Tam sıfırda yön tanımsızdır. Çıktı yine birim uzunlukta kalsın.
    y[norm[:, 0] == 0, 0] = 1.
    return y


def fit(x, z, seed=1, steps=600):
    """N×D gözlemlerden N×d gelecek vektörlerini Adam ile kestirmeyi öğren."""
    x, z = (np.asarray(a, dtype=np.float32) for a in (x, z))
    if x.ndim != 2 or z.ndim != 2 or len(x) != len(z) or not x.size or not z.size:
        raise ValueError("Eşit satır sayılı iki dolu matris gerekli.")
    if not np.isfinite(x).all() or not np.isfinite(z).all():
        raise ValueError("Eğitim girdileri sonlu olmalı.")
    if not isinstance(steps, (int, np.integer)) or steps < 0:
        raise ValueError("Adım sayısı negatif olmayan bir tamsayı olmalı.")
    norm = np.linalg.norm(z.astype(np.float64), axis=1, keepdims=True)
    if (norm == 0).any():
        raise ValueError("Gelecek vektörlerinin normu sıfır olamaz.")
    z = (z / norm).astype(np.float32)
    mu = x.mean(axis=0, dtype=np.float64).astype(np.float32)
    std = x.std(axis=0, dtype=np.float64)
    scale = np.divide(1., std, out=np.zeros_like(std), where=std > 0).astype(np.float32)
    x = (x - mu) * scale

    rng = np.random.default_rng(seed)
    dims = (x.shape[1], 128, 96, z.shape[1])
    p = {}
    for i, (a, b) in enumerate(zip(dims, dims[1:]), 1):
        gain = 2. if i < 3 else 1. / b
        w = rng.standard_normal((a, b), dtype=np.float32)
        w *= (gain / a) ** .5
        p[f"w{i}"] = w
        p[f"b{i}"] = np.zeros(b, dtype=np.float32)
    m = {key: np.zeros_like(w) for key, w in p.items()}
    v = {key: np.zeros_like(w) for key, w in p.items()}
    for step in range(1, steps + 1):
        idx = rng.integers(len(x), size=128)
        a = x[idx]
        y, h, s, k, t = _forward(p, a)
        # Birim hedefe karesel hata. Çıktının yönünü tahminde al.
        dy = (y - z[idx]) / y.size
        dk = (dy @ p["w3"].T) * (t + k * (1. - t))
        dh = (dk @ p["w2"].T) * (s + h * (1. - s))
        grad = dict(w1=a.T @ dh, b1=dh.sum(0), w2=h.T @ dk,
                    b2=dk.sum(0), w3=k.T @ dy, b3=dy.sum(0))
        lr = .003 if step <= .8 * steps else .0012
        corr = (1. - .999 ** step) ** .5
        rate = lr * corr / (1. - .9 ** step)
        for key, g in grad.items():
            m[key] *= .9
            m[key] += .1 * g
            v[key] *= .999
            v[key] += .001 * g * g
            p[key] -= rate * m[key] / (np.sqrt(v[key]) + 1e-8 * corr)
    return dict(p, mu=mu, scale=scale)


if __name__ == "__main__":
    rng = np.random.default_rng(4709)
    x = rng.standard_normal((4096, 24), dtype=np.float32)
    x[:, -1] = 1.
    z = np.tanh(x[:, :8] + .5 * x[:, 8:16] * x[:, 16:24])
    z /= np.linalg.norm(z, axis=1, keepdims=True)
    p = fit(x[:3584], z[:3584])
    y = predict(p, x[3584:])
    assert y.shape == (512, 8) and y.dtype == np.float32
    np.testing.assert_allclose(np.linalg.norm(y, axis=1), 1., atol=1e-6)
    dogru = (y * z[3584:]).sum(axis=1).mean()
    kaymis = (y * np.roll(z[3584:], 1, axis=0)).sum(axis=1).mean()
    assert dogru > .9 and abs(kaymis) < .1
    print(f"Ortalama kosinüs, eşleşen {dogru:.5f}, kaydırılmış {kaymis:.5f}.")
