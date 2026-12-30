"""İkinci geçiş, aynı gözlemler ve dondurulmuş ilk kestirimden artığı öğrenir."""
import numpy as np
import ileri


def _board(x, d=None):
    x = np.asarray(x, np.float32)
    if (x.ndim != 3 or x.shape[1] != 17 or x.shape[2] < 2
            or (d is not None and x.shape[2] != d) or not np.isfinite(x).all()):
        raise ValueError("Sonlu (N,17,d) pano gerekli.")
    return x.reshape(len(x), 17*x.shape[2])


def first(p, x):
    """İlk başlığın birim yönü. İkinci başlığın girdisi de aynıdır."""
    return ileri.predict(p, _board(x, len(p["b3"])))


def _review(p, a):
    h = np.tanh(a @ p['rw'] + p['rb'])
    k = np.tanh(h @ p['rv'] + p['rc'])
    return k @ p['ro'] + p['rd'], h, k


def predict(p, x):
    a = _board(x, len(p["b3"]))
    y = ileri.predict(p, a)
    r = (np.concatenate((a, y), axis=1) - p['rmu']) * p['rscale']
    out = y + _review(p, r)[0]
    norm = np.linalg.norm(out.astype(np.float64), axis=1, keepdims=True)
    return np.divide(out, norm, out=y, where=norm > 0)


def fit(x, z, seed=1, steps=1800):
    """İki ayrık rastgele alt küme. Adım bütçesi iki başlık arasında paylaşılır."""
    a = _board(x)
    z = np.asarray(z, np.float32)
    if len(a) < 2 or z.shape != (len(a), a.shape[1]//17) or not np.isfinite(z).all():
        raise ValueError("En az iki eşleşmiş pano ve sonlu (N,d) hedef gerekli.")
    if not isinstance(steps, (int, np.integer)) or steps < 0:
        raise ValueError("Adım sayısı negatif olmayan tamsayı olmalı.")
    norm = np.linalg.norm(z.astype(np.float64), axis=1, keepdims=True)
    if (norm == 0).any():
        raise ValueError("Hedef yönü tanımsız.")
    z = (z / norm).astype(np.float32)
    rng = np.random.default_rng(seed)
    i, j = np.array_split(rng.permutation(len(a)), 2)
    n1 = steps // 2
    p = ileri.fit(a[i], z[i], seed=int(rng.integers(2**31)), steps=n1)
    # İkinci başlığın örnekleri ilk başlığın eğitiminde yer almadı.
    y = ileri.predict(p, a[j])
    target = z[j] - y
    b = np.concatenate((a[j], y), axis=1)
    p['rmu'] = b.mean(axis=0, dtype=np.float64).astype(np.float32)
    std = b.std(axis=0, dtype=np.float64)
    p['rscale'] = np.divide(1., std, out=np.zeros_like(std), where=std > 0).astype(np.float32)
    b = (b - p['rmu']) * p['rscale']
    d = z.shape[1]
    def weight(u, v):
        return rng.standard_normal((u, v), dtype=np.float32) / u**.5
    r = dict(rw=weight(b.shape[1], 96), rb=np.zeros(96, 'f'),
             rv=weight(96, 64), rc=np.zeros(64, 'f'),
             ro=np.zeros((64, d), 'f'), rd=np.zeros(d, 'f'))
    m = {k: np.zeros_like(w) for k, w in r.items()}
    v = {k: np.zeros_like(w) for k, w in r.items()}
    n2 = steps - n1
    for t in range(1, n2+1):
        idx = rng.integers(len(b), size=128)
        u = b[idx]
        delta, h, k = _review(r, u)
        e = delta - target[idx]
        # Logaritmik kayıp. Büyük hataların etkisi sürekli olarak azalır.
        progress = t/n2
        de = e / (len(u) * (1 + 32*progress**2 * (e*e).sum(axis=1, keepdims=True)))
        dk = (de @ r['ro'].T) * (1 - k*k)
        dh = (dk @ r['rv'].T) * (1 - h*h)
        grads = dict(ro=k.T @ de, rd=de.sum(0), rv=h.T @ dk,
                     rc=dk.sum(0), rw=u.T @ dh, rb=dh.sum(0))
        corr = (1 - .999**t)**.5
        rate = .003*(1 - .9*progress**3) * corr / (1 - .9**t)
        for name, w in r.items():
            g = grads[name]
            m[name] *= .9
            m[name] += .1*g
            v[name] *= .999
            v[name] += .001*g*g
            w -= rate*m[name]/(np.sqrt(v[name]) + 1.e-8*corr)
    return dict(p, **r)
