"""Bağlarca ses paketinden ortak CCA eksenine öğrenilmiş izdüşüm."""
import numpy as np


def _frames(a):
    # ses4.unpack ile aynı dört bitlik kod çözümü.
    a = np.asarray(a)
    if a.shape[1:] != (33, 28) or a.dtype != np.uint8:
        raise ValueError('Ses paketi uint8 (N, 33, 28) biçiminde olmalı.')
    q = a[:, 1:, 12:]
    x = np.stack((q >> 4, q & 15), axis=-1)
    return x.reshape(len(a), 128, 8).astype('f') * (2/15) - 1


def _forward(m, x):
    # Ardışık iki zaman konumu aynı bant süzgeçlerini kullanır.
    h = np.tanh(x @ m['w'] + m['b']).reshape(-1, 128, 8)
    a = np.concatenate((h[:, :-1], h[:, 1:]), axis=2).reshape(-1, 16)
    z = np.tanh(a @ m['v'] + m['c'])
    pool = z.reshape(-1, 127, 8).sum(1) / 8
    return pool @ m['u'] + m['d'], (h, a, z, pool)


def fit(a, teacher):
    """Yalnız eğitim çiftlerinin ortak CCA düğümlerini hedefler."""
    x = _frames(a)
    t = np.asarray(teacher, dtype='f')
    if t.shape != (len(x),) or not np.isfinite(t).all():
        raise ValueError('Her ses için bir sonlu CCA hedefi gerekli.')
    knots, pos = np.unique(t, return_inverse=True)
    if len(knots) < 2:
        raise ValueError('En az iki farklı hedef gerekli.')
    axis = np.linspace(-1.5, 1.5, len(knots), dtype='f')
    y = axis[pos]
    r = np.random.default_rng(700018)
    def init(i, j):
        return r.normal(0, 1/np.sqrt(i), (i, j)).astype('f')
    m = dict(w=init(8, 8), b=np.zeros(8, 'f'), v=init(16, 8),
             c=np.zeros(8, 'f'), u=init(8, 1).ravel(), d=np.zeros(1, 'f'))
    avg = {k:np.zeros_like(v) for k,v in m.items()}
    sq = {k:np.zeros_like(v) for k,v in m.items()}
    step = 0
    for epoch in range(100):
        lr = .014 * (.05 + .95 * np.cos(np.pi * epoch / 200)**2)
        for ix in np.array_split(r.permutation(len(x)), (len(x)+127)//128):
            batch = x[ix].reshape(-1, 8)
            pred, (h, a2, z, pool) = _forward(m, batch)
            err = pred - y[ix]
            dy = err / np.sqrt(err**2 + .04**2) / len(ix)
            dz = (dy[:,None,None] * (m['u']/8) *
                  (1-z.reshape(-1, 127, 8)**2)).reshape(-1, 8)
            da = (dz @ m['v'].T).reshape(-1, 127, 16)
            dh = np.zeros_like(h)
            dh[:, :-1] += da[:, :, :8]
            dh[:, 1:] += da[:, :, 8:]
            dh = (dh * (1-h*h)).reshape(-1, 8)
            grad = dict(w=batch.T @ dh, b=dh.sum(0), v=a2.T @ dz,
                        c=dz.sum(0), u=pool.T @ dy, d=dy.sum())
            step += 1
            rate = lr * np.sqrt(1-.999**step) / (1-.9**step)
            for k, g in grad.items():
                avg[k] = .9*avg[k] + .1*g
                sq[k] = .999*sq[k] + .001*g*g
                m[k] -= rate * avg[k] / (np.sqrt(sq[k]) + 1e-8)
    return dict(m, knots=knots, axis=axis)


def predict(m, a):
    """Her kaydı bağımsız olarak tek bir sürekli CCA değerine dönüştür."""
    x = _frames(a)
    out = np.empty(len(x), 'f')
    for start in range(0, len(x), 128):
        idx = slice(start, start+128)
        y, _ = _forward(m, x[idx].reshape(-1, 8))
        out[idx] = np.interp(y, m['axis'], m['knots'])
    return out
