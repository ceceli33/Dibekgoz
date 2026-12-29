"""Kayan ortalamaların gerçekleşen hatalarından yeni tahmine ayrılan payı öğrenir."""
import numpy as np

_WINDOWS = (1, 2, 4, 8, 16)
_K = len(_WINDOWS)


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-8)


def _data(obs):
    x = np.asarray(obs, dtype=np.float32)
    if x.ndim != 3 or x.shape[-1] != 32 or not x.size or not np.isfinite(x).all():
        raise ValueError('Sonlu ve boş olmayan N × T × 32 duyum dizisi gerekiyor.')
    return _unit(x)


def _views(x):
    n = len(x)
    sums = np.zeros((n, _K, 32), 'f')
    counts = np.zeros(_K, 'f')
    prior = np.zeros_like(sums)
    fast = np.zeros((n, _K), 'f')
    slow = np.zeros_like(fast)
    last = np.zeros_like(fast)
    for t, z in enumerate(x.transpose(1, 0, 2)):
        # t anındaki duyum, bir önceki adımda üretilen tahminleri değerlendirir.
        err = 1. - (prior*z[:, None]).sum(-1) if t else np.zeros_like(fast)
        fast += (err-fast)*.5
        slow += (err-slow)*.1
        sums += z[:, None]
        for i, width in enumerate(_WINDOWS):
            if t >= width:
                sums[:, i] -= x[:, t-width]
            else:
                counts[i] += 1
        mean = sums / counts[None, :, None]
        norm = np.linalg.norm(mean, axis=2)
        feat = np.concatenate([err, last, fast, slow, norm], axis=1)
        prior = mean / np.maximum(norm[:, :, None], 1e-8)
        last = err
        yield feat, prior


def _net(p, x):
    w, b, v, c = p
    h = np.tanh(x @ w + b)
    z = h @ v + c
    a = np.exp(z - z.max(axis=1, keepdims=True))
    return h, a / a.sum(axis=1, keepdims=True)


def fit(obs, seed):
    x = _data(obs)
    if x.shape[1] < 2:
        raise ValueError('Eğitim için en az iki gözlem gerekli.')
    features, grams, hits = [], [], []
    for t, (f, y) in enumerate(_views(x[:, :-1])):
        features.append(f)
        grams.append(y @ y.transpose(0, 2, 1))
        hits.append((y*x[:, t+1, None]).sum(axis=2))
    f, gram, hit = map(np.concatenate, (features, grams, hits))
    avg = f.mean(0, dtype='d').astype('f')
    scale = np.sqrt(f.var(0, dtype='d') + .001).astype('f')
    f = (f - avg) / scale
    rng = np.random.default_rng(seed)
    def layer(i, j):
        return [(rng.standard_normal((i,j))/np.sqrt(i)).astype('f'), np.zeros(j, 'f')]
    p = layer(f.shape[1], 24) + layer(24, _K)
    m = [np.zeros_like(q) for q in p]
    v = [np.zeros_like(q) for q in p]
    step = 0
    for lr in (.005, .005, .004, .004, .003, .003, .002, .001):
        order = rng.permutation(len(f))
        for start in range(0,len(f),512):
            ix = order[start:start+512]
            z = f[ix]
            h, a = _net(p, z)
            # 1 - cos(tahmin, sonraki gerçek duyum), boyut küçültmek için Gram matrisi.
            ga = (gram[ix] @ a[:, :, None])[:, :, 0]
            r2 = np.maximum((a*ga).sum(1, keepdims=True), 1e-8)
            u = hit[ix]
            da = (ga*((a*u).sum(1, keepdims=True)/r2)-u) / np.sqrt(r2)
            dz = a*(da-(a*da).sum(1, keepdims=True))/len(a)
            dh = (dz @ p[2].T)*(1.-h*h)
            step += 1
            rate = lr*np.sqrt(1.-.999**step)/(1.-.9**step)
            for j, g in enumerate([z.T@dh, dh.sum(0), h.T@dz, dz.sum(0)]):
                m[j] += .1*(g-m[j])
                v[j] += .001*(g*g-v[j])
                p[j] -= rate*m[j]/(np.sqrt(v[j])+1e-8)
    return [avg, scale, *p]


def predict(p, obs):
    x = _data(obs)
    out = np.empty_like(x)
    for t, (f, y) in enumerate(_views(x)):
        _, a = _net(p[2:], (f-p[0])/p[1])
        out[:, t] = _unit((a[:, None] @ y)[:, 0])
    return out
