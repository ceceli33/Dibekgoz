"""Eski ağırlıkların ortak hücrelerini yalnız kendi tepkilerinden damıt."""
import numpy as np


def _pairs(z):
    return np.array(np.meshgrid(z, z)).reshape(2, -1).T


def _relu(x, w, bias=0):
    return (np.maximum(x @ w + bias, 0) + np.maximum(x @ w[::-1] + bias, 0)) * .5


def _targets(models):
    signatures = []
    for m in models:
        z = m['z']
        h = _relu(_pairs(z), m['in'], m['bias'])
        signatures.append(((h @ m['out'] + m['offset']) / z.std()).T)
    owner = np.repeat(np.arange(len(models)), [len(s) for s in signatures])
    s = np.vstack(signatures).astype(float)
    sq = (s * s).mean(axis=1)
    near = sq[:, None] + sq[None, :] - 2 * (s @ s.T) / s.shape[1] < .15 ** 2
    minimum = int(np.ceil(.90 * len(models)))
    peaks = []
    while True:
        count = near.sum(axis=1)
        i = count.argmax()
        if count[i] < minimum:
            break
        use = near[i].copy()
        voters = np.unique(owner[use])
        if len(voters) >= minimum:
            # Aynı kaydın benzer hücreleri tek oy ve tek imza sağlar.
            votes = [np.median(s[use & (owner == v)], axis=0) for v in voters]
            peaks.append(np.median(votes, axis=0))
        near[use, :] = False
        near[:, use] = False
    if not peaks:
        raise ValueError('Ortak tepki bulunamadı.')
    return np.column_stack(peaks)


def compress(models):
    """Kayıtlardan ortak koordinatları ve en çok sekiz yönü öğren."""
    models = list(models)
    target = _targets(models)
    knots = np.median([m['knots'] for m in models], axis=0)
    z = np.median([m['z'] for m in models], axis=0).astype(float)
    z /= z.std()
    w = np.hstack([m['in'] for m in models]).astype(float)
    w /= np.maximum(np.linalg.norm(w, axis=0), 1e-12)
    h = _relu(_pairs(z), w)
    norms = np.maximum(np.linalg.norm(h, axis=0), 1e-12)
    residual = target
    chosen = []
    for _ in range(min(8, w.shape[1])):
        score = np.linalg.norm(h.T @ residual, axis=1) / norms
        score[chosen] = -1
        chosen.append(score.argmax())
        a = h[:, chosen]
        out = np.linalg.lstsq(a, target, rcond=None)[0]
        residual = target - a @ out
    return {'knots': knots, 'z': z, 'in': w[:, chosen], 'out': out,
            'bias': np.zeros(len(chosen)), 'offset': np.zeros(target.shape[1])}
