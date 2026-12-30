"""İki eşzamanlı gözlem dizisinden çift yönlü InfoNCE ile bağ öğren."""
import numpy as np

__all__ = ["fit", "transform"]


def _matrix(x):
    a = np.asarray(x, dtype=np.float32)
    if a.ndim != 2 or not a.shape[1] or not np.isfinite(a).all():
        raise ValueError("Girdi sonlu değerlerden oluşan (N, F) matrisi olmalı.")
    return a


def _prepare(x):
    # Yalnızca eğitim gözlemlerinin istatistikleri. Düzenleme, düşük
    # varyanslı bileşenlerdeki gürültünün aşırı büyütülmesini sınırlar.
    mu = x.mean(axis=0, dtype=np.float64).astype(np.float32)
    z = x - mu
    scale = np.sqrt((z * z).mean(axis=0))
    np.maximum(scale, max(1e-8, scale.max() * 1e-4), out=scale)
    z /= scale
    eig, v = np.linalg.eigh((z.T @ z) / len(z))
    keep = slice(-128, None)
    proj = v[:, keep] / np.sqrt(np.maximum(eig[keep], 0) + 0.1)
    proj = np.ascontiguousarray(proj / scale[:, None])
    return mu, proj, (x - mu) @ proj


def _unit(a):
    norm = np.linalg.norm(a, axis=1, keepdims=True)
    # Tam sıfır vektörleri aynı sabit birim vektöre eşle.
    zero = norm[:, 0] == 0
    norm[zero] = 1
    a = a / norm
    a[zero, 0] = 1
    return a, norm


def _init(z, d, rng):
    gain = 1 / np.sqrt(max(1, (z * z).sum(axis=1).mean()))
    w = rng.standard_normal((z.shape[1], 48), dtype=np.float32) * np.float32(gain)
    v = rng.standard_normal((48, d), dtype=np.float32) / np.float32(np.sqrt(48))
    return [w, np.zeros(48, np.float32), v, np.zeros(d, np.float32)]


def _forward(z, weights, rng=None):
    w, b, v, c = weights
    h = np.tanh(z @ w + b)
    mask = 1 if rng is None else (rng.random(h.shape, dtype=np.float32) >= 0.2) / np.float32(0.8)
    out, norm = _unit((h * mask) @ v + c)
    return out, (z, h, mask, out, norm, v)


def _backward(grad, cache):
    z, h, mask, out, norm, v = cache
    g = (grad - (grad * out).sum(axis=1, keepdims=True) * out) / norm
    dh = (g @ v.T) * mask * (1 - h * h)
    return [z.T @ dh, dh.sum(axis=0), (h * mask).T @ g, g.sum(axis=0)]


def _softmax(a):
    p = np.exp(a - a.max(axis=1, keepdims=True))
    return p / p.sum(axis=1, keepdims=True)


def _contrast(u, v, tau=0.15):
    # Aynı satırdaki iki gözlem pozitif, kümedeki diğer eşleşmeler negatif.
    logits = (u @ v.T) / tau
    grad = _softmax(logits) + _softmax(logits.T).T
    grad.flat[::len(u) + 1] -= 2
    grad /= 2 * len(u) * tau
    return grad @ v, grad.T @ u


def fit(x, y, d=16, seed=1, steps=400):
    """Eşzamanlı satırları verilen iki matristen NPZ uyumlu parametreler öğren."""
    x, y = _matrix(x), _matrix(y)
    if len(x) != len(y) or len(x) < 2:
        raise ValueError("En az iki eşzamanlı gözlem çifti gerekli.")
    if d < 1 or steps < 1:
        raise ValueError("d ve steps pozitif olmalı.")
    rng = np.random.default_rng(seed)
    p, data, weights = {}, [], []
    for i, a in enumerate((x, y)):
        mu, proj, z = _prepare(a)
        p[f"mu{i}"], p[f"proj{i}"] = mu, proj
        data.append(z)
        weights.append(_init(z, d, rng))
        p.update({f"{name}{i}": w for name, w in zip(("w", "b", "v", "c"), weights[i])})

    params = weights[0] + weights[1]
    first = [np.zeros_like(w) for w in params]
    second = [np.zeros_like(w) for w in params]
    batch = min(128, len(x))
    for step in range(1, steps + 1):
        idx = rng.choice(len(x), batch, replace=False)
        u, cu = _forward(data[0][idx], weights[0], rng)
        v, cv = _forward(data[1][idx], weights[1], rng)
        du, dv = _contrast(u, v)
        grads = _backward(du, cu) + _backward(dv, cv)
        # Adam ve eğitim sonuna doğru azalan adım boyu.
        lr = 0.003 * (1 - 0.9 * step / steps)
        alpha = np.float32(lr * np.sqrt(1 - 0.999**step) / (1 - 0.9**step))
        for w, g, a, b in zip(params, grads, first, second):
            a *= 0.9
            a += 0.1 * g
            b *= 0.999
            b += 0.001 * g * g
            w -= alpha * a / (np.sqrt(b) + 1e-8)
    return p


def transform(p, x, m):
    """m=0 ilk, m=1 ikinci türün satırlarını ortak birim küreye taşır."""
    if m not in (0, 1):
        raise ValueError("Gözlem türü 0 veya 1 olmalı.")
    a = _matrix(x)
    if a.shape[1] != p[f"mu{m}"].size:
        raise ValueError("Özellik sayısı eğitimle uyuşmuyor.")
    z = (a - p[f"mu{m}"]) @ p[f"proj{m}"]
    return _forward(z, [p[f"{name}{m}"] for name in ("w", "b", "v", "c")])[0]
