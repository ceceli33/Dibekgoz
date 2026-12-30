"""Görünür üçlüleri ortak bir kapılı bellekte, pano sırasıyla işle."""
import numpy as np


def _input(x, d=None):
    x = np.asarray(x, dtype=np.float32)
    if (x.ndim != 3 or x.shape[1] != 17 or not 2 <= x.shape[2] <= 5
            or (d is not None and d != x.shape[2]) or not np.isfinite(x).all()):
        raise ValueError("Sonlu (N,17,d) girdi bekleniyor, 2 ≤ d ≤ 5.")
    return x


def _init(d, rng):
    p = {}
    width = 16
    for name, a, b in (("enc", 3*d, 32), ("cell", 32, 2*width),
                       ("query", 2*d, width), ("mix", 3*width, 64),
                       ("out", 64, d)):
        p[name] = rng.standard_normal((a, b), dtype=np.float32) / a**.5
        p["b_" + name] = np.zeros(b, dtype=np.float32)
    p["prev"] = rng.standard_normal((width, width), dtype=np.float32) / width**.5
    return p


def _memory(p, x):
    n, _, d = x.shape
    a = x[:, :15].reshape(n*5, 3*d)
    u = np.tanh(a @ p["enc"] + p["b_enc"])
    # İki çıkış da her konumda aynı katsayıları kullanır.
    c, logit = (u @ p["cell"] + p["b_cell"]).reshape(n, 5, 2, -1).transpose(2, 1, 0, 3)
    c = np.tanh(c)
    h = np.zeros((6, n, c.shape[-1]), dtype=c.dtype)
    g = np.empty_like(c)
    for t in range(5):
        g[t] = .5 + .5 * np.tanh(.5 * (logit[t] + h[t] @ p["prev"]))
        h[t+1] = h[t] + g[t] * (c[t] - h[t])
    return a, u, c, h, g


def _forward(p, x):
    mem = _memory(p, x)
    h = mem[3][-1]
    q = x[:, 15:].reshape(len(x), 2*x.shape[-1])
    v = np.tanh(q @ p["query"] + p["b_query"])
    r = np.concatenate((h, v, h*v), axis=1)
    f = np.tanh(r @ p["mix"] + p["b_mix"])
    return f @ p["out"] + p["b_out"], (mem, q, v, r, f)


def _backward(p, cache, dy):
    (a, u, c, states, g), q, v, r, f = cache
    grads = {}

    def dense(name, x, delta):
        grads[name] = x.T @ delta
        grads["b_" + name] = delta.sum(axis=0)

    dense("out", f, dy)
    df = (dy @ p["out"].T) * (1. - f*f)
    dense("mix", r, df)
    dh, dv, dp = (df @ p["mix"].T).reshape(len(v), 3, v.shape[1]).transpose(1, 0, 2)
    dense("query", q, (dv + dp * states[-1]) * (1. - v*v))
    dh = dh + dp*v
    # Geri yayılımda hem önceki durumun doğrudan katkısını hem de kapı
    # üzerindeki dolaylı etkisini geriye taşı.
    delta = np.empty((len(v), 5, 2, v.shape[1]), dtype=v.dtype)
    dc, dl = delta.transpose(2, 1, 0, 3)
    for t in range(4, -1, -1):
        write = dh * g[t]
        dc[t] = write * (1. - c[t]*c[t])
        dl[t] = write * (1. - g[t]) * (c[t] - states[t])
        dh = dh - write + dl[t] @ p["prev"].T
    grads["prev"] = states[:-1].reshape(-1, v.shape[1]).T @ dl.reshape(-1, v.shape[1])
    delta = delta.reshape(len(u), -1)
    dense("cell", u, delta)
    dense("enc", a, (delta @ p["cell"].T) * (1. - u*u))
    return grads


def fit(x, z, seed=1, steps=1800):
    """Yalnızca sonraki gözlem z üzerinden, 128 örnekli Adam adımları."""
    x = _input(x)
    z = np.asarray(z, dtype=np.float32)
    if not len(x) or z.shape != (len(x), x.shape[-1]) or not np.isfinite(z).all():
        raise ValueError("Eşit satır sayılı dolu pano ve (N,d) biçimli sonlu hedef gerekli.")
    if not isinstance(steps, (int, np.integer)) or steps < 0:
        raise ValueError("Adım sayısı negatif olmayan tamsayı olmalı.")
    rng = np.random.default_rng(seed)
    p = _init(x.shape[-1], rng)
    m = {k: np.zeros_like(w) for k, w in p.items()}
    v = {k: np.zeros_like(w) for k, w in p.items()}
    for step in range(1, steps+1):
        idx = rng.integers(len(x), size=128)
        y, cache = _forward(p, x[idx])
        e = y - z[idx]
        # Kayıp log(1 + s ||e||²) / (2s), s sıfıra yaklaşırken karesel.
        # Tüm örnekler sürekli katkı verir. Kapı için ek denetim yok.
        progress = step / steps
        strength = 25. * progress**3
        dy = e / (len(e) * (1. + strength * (e*e).sum(1, keepdims=True)))
        grad = _backward(p, cache, dy)
        lr = .004 * (1. - .9 * progress**3)
        corr = (1. - .999**step)**.5
        rate = lr * corr / (1. - .9**step)
        for k, w in p.items():
            m[k] *= .9
            m[k] += .1 * grad[k]
            v[k] *= .999
            v[k] += .001 * grad[k] * grad[k]
            w -= rate * m[k] / (np.sqrt(v[k]) + 1e-8*corr)
    return p


def predict(p, x):
    """Pano başına birim uzunlukta bir tahmin, biçim (N,d)."""
    x = _input(x, len(p["b_out"]))
    out = np.empty((len(x), x.shape[-1]), dtype=np.float32)
    for i in range(0, len(x), 2048):
        y, _ = _forward(p, x[i:i+2048])
        norm = np.linalg.norm(y.astype(np.float64), axis=1, keepdims=True)
        np.divide(y, norm, out=y, where=norm > 0)
        y[norm[:, 0] == 0, 0] = 1.
        out[i:i+2048] = y
    return out


def weights(p, x):
    """Beş adımın kanal ortalamalı güncelleme kapıları, biçim (N,5)."""
    x = _input(x, len(p["b_out"]))
    out = np.empty((len(x), 5), dtype=np.float32)
    for i in range(0, len(x), 2048):
        g = _memory(p, x[i:i+2048])[-1]
        out[i:i+2048] = g.mean(axis=2).T
    return out
