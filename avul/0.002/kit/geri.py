"""Geçmişten geri çağırma. Her t'de yalnızca t ve önceki duyumlar okunur."""
import numpy as np

_W = 8
_ROW, _COL = np.triu_indices(_W, 1)
_F = np.float32


def _unit(obs):
    a = np.asarray(obs, dtype=_F)
    if a.ndim != 3 or a.shape[2] != 32 or min(a.shape) < 1 or not np.isfinite(a).all():
        raise ValueError("Sonlu, boş olmayan N × T × 32 etkinlikler bekleniyor.")
    return a / np.maximum(1e-8, np.linalg.norm(a, axis=-1, keepdims=True))


def _views(x):
    # Sol dolgu kayıt değildir. Sıfır vektörlü gerçek bir duyum ise geçerlidir.
    n, t, d = x.shape
    buf = np.pad(x, ((0, 0), (_W-1, 0), (0, 0)))
    win = np.lib.stride_tricks.sliding_window_view(buf, _W, axis=1)
    v = win.reshape(n*t, d, _W).transpose(0, 2, 1)
    valid = np.tile(np.arange(t)[:, None] >= np.arange(_W-1, -1, -1), (n, 1))
    gram = v @ v.transpose(0, 2, 1)
    feat = np.concatenate([gram[:, _ROW, _COL], valid], axis=1)
    return v, gram, feat, valid


def _forward(p, x, valid):
    w, b, u, c, q, e = p
    h = np.tanh(x @ w + b)
    z = np.tanh(h @ u + c)
    score = np.where(valid, z @ q + e, -np.inf)
    pay = np.exp(score - score.max(axis=1, keepdims=True))
    return h, z, pay / pay.sum(axis=1, keepdims=True)


def fit(obs, seed):
    x = _unit(obs)
    if x.shape[1] < 2:
        raise ValueError("Eğitim için en az iki ardışık duyum gerekir.")
    v, gram, feat, valid = _views(x[:, :-1])
    target = x[:, 1:].reshape(-1, 32)
    overlap = np.einsum("bkd,bd->bk", v, target)
    rng = np.random.default_rng(seed)
    dim = feat.shape[1]
    mean = feat.mean(0, dtype=np.float64).astype(_F)
    scale = np.sqrt(feat.var(0, dtype=np.float64) + .001).astype(_F)
    feat = (feat - mean) / scale
    p = []
    for a, b in ((dim, 32), (32, 16), (16, _W)):
        p.extend([(rng.standard_normal((a, b)) / np.sqrt(a)).astype(_F),
                  np.zeros(b, dtype=_F)])
    m = [np.zeros_like(w) for w in p]
    s = [np.zeros_like(w) for w in p]
    step = 0
    for rate in (.004, .004, .004, .003, .002, .001):
        perm = rng.permutation(len(feat))
        for j in range(0, len(perm), 512):
            ix = perm[j:j+512]
            a = feat[ix]
            h, z, pay = _forward(p, a, valid[ix])
            # L = ||Vᵀ pay - hedef||² / 2. Hedef yalnızca bu türevde yer alır.
            diff = np.einsum("bij,bj->bi", gram[ix], pay) - overlap[ix]
            ds = pay * (diff - (diff*pay).sum(1, keepdims=True)) / len(ix)
            dz = (ds @ p[4].T) * (1 - z*z)
            dh = (dz @ p[2].T) * (1 - h*h)
            grads = (a.T @ dh, dh.sum(0), h.T @ dz, dz.sum(0), z.T @ ds, ds.sum(0))
            step += 1
            for w, mom, sq, g in zip(p, m, s, grads):
                mom *= .9
                mom += .1*g
                sq *= .999
                sq += .001*g*g
                w -= rate*(mom/(1-.9**step))/(np.sqrt(sq/(1-.999**step))+1.e-7)
    return [mean, scale, *p]


def predict(p, obs):
    x = _unit(obs)
    v, _, feat, valid = _views(x)
    _, _, pay = _forward(p[2:], (feat-p[0])/p[1], valid)
    return np.einsum("bk,bkd->bd", pay, v).reshape(x.shape)
