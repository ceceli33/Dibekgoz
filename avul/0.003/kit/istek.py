"""Gözlem isteği · eğitimde öğrenilen net yarar, karar anında yalnız ilk tahmin."""
import numpy as np

COST = 0.05


def _check(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 32 or not np.isfinite(x).all():
        raise ValueError("Sonlu [N,32] tahmin vektörleri gerekli.")
    return x


def _unit(x):
    return x / np.maximum(1e-9, np.linalg.norm(x, axis=1, keepdims=True))


def _input(x):
    return np.column_stack((x, np.linalg.norm(x, axis=1)))


def _features(x, mu, sigma, w):
    u = (_input(x) - mu) / sigma
    return np.column_stack((u, np.maximum(0., u @ w)))


def fit(y0, y1, z, seed):
    """Ayrı eğitim akışında her iki okumayı gözlenen sonraki etkinlikle karşılaştır."""
    a, b, z = map(_check, (y0, y1, z))
    if not len(a) or a.shape != b.shape or a.shape != z.shape:
        raise ValueError("Eşlenmiş ve boş olmayan eğitim dizileri gerekli.")
    gain = ((_unit(b) - _unit(a)) * _unit(z)).sum(axis=1) - COST
    x = _input(a)
    mu = x.mean(axis=0)
    sigma = np.maximum(x.std(axis=0), 1e-5)
    w = np.random.default_rng(seed).normal(0., 1. / np.sqrt(33.), (33, 40))
    h = _features(a, mu, sigma, w)
    center = h.mean(axis=0)
    h -= center
    mean = gain.mean()
    beta = np.linalg.solve(h.T @ h + .02 * len(h) * np.eye(h.shape[1]),
                           h.T @ (gain - mean))
    bias = np.array([mean - center @ beta])
    return [q.astype(np.float32) for q in (mu, sigma, w, beta, bias)]


def decide(p, y0):
    """Net yarar beklentisi pozitif olan örnekler için True döndür."""
    mu, sigma, w, beta, bias = p
    x = _check(y0)
    return (_features(x, mu, sigma, w) @ beta + bias) > 0.
