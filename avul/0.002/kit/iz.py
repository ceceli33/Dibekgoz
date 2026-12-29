"""Kısa kayıtlar ve farklı hızlarda tutulan izlerden gelecek duyumu öğrenir."""
import numpy as np

# Bunlar zaman sabitleridir. Karışımdaki ağırlıklar öğrenilir.
_RATE = np.exp2(-np.arange(1, 5, dtype=np.float32))[:, None]
_PAIRS = np.triu_indices(8, 1)


def _unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)


def _input(obs):
    x = np.asarray(obs, dtype=np.float32)
    if x.ndim != 3 or x.shape[-1] != 32 or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError('Sonlu, N × T × 32 etkinlikler bekleniyor.')
    return _unit(x)


def _traces(x):
    """Her satırın ilk gözlemi o satırdaki tüm izleri başlatır."""
    recent = np.repeat(x[:, :1], 4, axis=1)
    smooth = recent.copy()
    for z in x.transpose(1, 0, 2):
        recent[:, 1:] = recent[:, :-1].copy()
        recent[:, 0] = z
        smooth += _RATE * (z[:, None] - smooth)
        length = np.linalg.norm(smooth, axis=2)
        values = np.concatenate((recent, smooth / np.maximum(length[:, :, None], 1e-8)), axis=1)
        cos = values @ values.transpose(0, 2, 1)
        features = np.concatenate((cos[:, _PAIRS[0], _PAIRS[1]], length), axis=1)
        yield features, values


def _weights(theta, features):
    w, b, v, c = theta
    hidden = np.tanh(features @ w + b)
    score = hidden @ v + c
    mass = np.exp(score - score.max(1, keepdims=True))
    return hidden, mass / mass.sum(1, keepdims=True)


def fit(obs, seed):
    x = _input(obs)
    if not len(x) or x.shape[1] < 2:
        raise ValueError('Eğitim için ardışık gözlemler gerekli.')
    rng = np.random.default_rng(seed)
    f, values = zip(*_traces(x[:, :-1]))
    f, values = np.concatenate(f), np.concatenate(values)
    target = x[:, 1:].transpose(1, 0, 2).reshape(-1, 32)
    mean = f.mean(0, dtype=np.float64).astype('f')
    scale = np.sqrt(f.var(0, dtype=np.float64) + .001).astype('f')
    f = (f - mean) / scale
    def init(i, j):
        return (rng.standard_normal((i, j)) / np.sqrt(i)).astype('f')
    theta = [init(32, 48), np.zeros(48, 'f'), init(48, 8), np.zeros(8, 'f')]
    first = [np.zeros_like(t) for t in theta]
    second = [np.zeros_like(t) for t in theta]
    step = 0
    for epoch in range(12):
        perm = rng.permutation(len(f))
        for start in range(0, len(f), 512):
            idx = perm[start:start+512]
            features, val = f[idx], values[idx]
            h, a = _weights(theta, features)
            # Yarım karesel hata, hedef bir sonraki gözlem.
            err = np.einsum('bi,bid->bd', a, val) - target[idx]
            da = np.einsum('bid,bd->bi', val, err)
            ds = a * (da - (a * da).sum(1, keepdims=True)) / len(idx)
            dh = (ds @ theta[2].T) * (1 - h*h)
            grad = [features.T @ dh, dh.sum(0), h.T @ ds, ds.sum(0)]
            step += 1
            rate = .003 * np.sqrt(1 - .999**step) / (1 - .9**step)
            for p, m, s, g in zip(theta, first, second, grad):
                m += .1 * (g - m)
                s += .001 * (g*g - s)
                p -= rate * m / (np.sqrt(s) + 1e-8)
    return [mean, scale, *theta]


def predict(p, obs):
    x = _input(obs)
    out = np.empty_like(x)
    mean, scale, *theta = p
    for t, (features, values) in enumerate(_traces(x)):
        _, a = _weights(theta, (features - mean) / scale)
        out[:, t] = np.einsum('bi,bid->bd', a, values)
    return out
