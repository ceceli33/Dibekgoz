"""AVUL 0.002 · Akışın kendi sonraki etkinliğinden bağ kuvvetlerini öğren."""
import numpy as np

_H, _K = 3, 16


def _norm(x):
    return np.sqrt(np.sum(x*x, axis=-1, keepdims=True) + 1e-12)


def _input(obs):
    x = np.asarray(obs, dtype=np.float32)
    if x.ndim != 3 or x.shape[-1] != 32 or not x.shape[0] or not x.shape[1]:
        raise ValueError("Beklenen biçim (N, T, 32)")
    return x / _norm(x)


def _step(p, m, z):
    # Her kanalın hem güncel duyumla hem diğer kanallarla iç çarpımı.
    gram = m @ m.swapaxes(1, 2)
    match = (m @ z[..., None])[..., 0]
    f = np.concatenate([gram.reshape(len(z), -1), match], axis=1)
    a = np.tanh(f @ p[0] + p[1])
    logits = a @ p[2] + p[3]
    g = 0.5 * (1 + np.tanh(logits[:, :_H] * 0.5))
    s = logits[:, _H:]
    r = np.exp(s - s.max(axis=1, keepdims=True))
    r /= r.sum(axis=1, keepdims=True)
    new = m + g[..., None] * (z[:, None] - m)
    out = (r[:, None, :] @ new)[:, 0]
    n = _norm(out)
    return new, out/n, (m, z, f, a, g, r, new, n)


def predict(p, obs):
    """Çıktının t satırı, t dahil önekten t+1 için hesaplanan yöndür."""
    x = _input(obs)
    m = np.zeros((len(x), _H, 32), x.dtype)
    out = np.empty_like(x)
    for t in range(x.shape[1]):
        m, out[:, t], _ = _step(p, m, x[:, t])
    return out


def _grad(p, x):
    # Kayıp 1 - kosinüs. Hedefler yalnız geri yayılımda kullanılır.
    trace = []
    m = np.zeros((len(x), _H, 32), x.dtype)
    for t in range(x.shape[1]-1):
        m, y, saved = _step(p, m, x[:, t])
        trace.append((saved, y, x[:, t+1]))
    dp = [np.zeros_like(v) for v in p]
    dm = np.zeros_like(m)
    for (m, z, f, a, g, r, new, n), y, target in reversed(trace):
        du = (y * (y*target).sum(axis=1, keepdims=True) - target) / n
        dr = (new @ du[..., None])[..., 0]
        ds = r * (dr - (r*dr).sum(axis=1, keepdims=True))
        dm += r[..., None] * du[:, None]
        dg = (dm * (z[:, None] - m)).sum(axis=2) * g * (1 - g)
        dl = np.concatenate([dg, ds], axis=1)
        dp[2] += a.T @ dl
        dp[3] += dl.sum(axis=0)
        da = (dl @ p[2].T) * (1 - a*a)
        dp[0] += f.T @ da
        dp[1] += da.sum(axis=0)
        df = da @ p[0].T
        dgram = df[:, :-_H].reshape(len(x), _H, _H)
        dm *= 1 - g[..., None]
        dm += df[:, -_H:, None] * z[:, None]
        dm += (dgram + dgram.swapaxes(1, 2)) @ m
    return [v / (len(x)*len(trace)) for v in dp]


def fit(obs, seed):
    x = _input(obs)
    if x.shape[1] < 2:
        raise ValueError("Eğitim için art arda iki duyum gerekir")
    rng = np.random.default_rng(seed)
    def init(a, b):
        return rng.normal(0, np.sqrt(2 / (a+b)), (a, b)).astype('f')
    p = [init(_H*(_H+1), _K), np.zeros(_K, 'f'),
         init(_K, 2*_H), np.zeros(2*_H, 'f')]
    first, second = [[np.zeros_like(v) for v in p] for _ in range(2)]
    step = 0
    for _ in range(6):
        order = rng.permutation(len(x))
        for j in range(0, len(x), 128):
            step += 1
            grad = _grad(p, x[order[j:j+128]])
            eta = np.float32(0.014 * np.sqrt(1-0.999**step) / (1-0.9**step))
            for w, d, a, b in zip(p, grad, first, second):
                a *= 0.9
                a += 0.1*d
                b *= 0.999
                b += 0.001*d*d
                w -= eta*a/(np.sqrt(b) + 1e-8)
    return p
