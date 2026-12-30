"""AVUL 0.003 adayı · ikili benzerlikler ile öğrenilen işaretli okuma."""
import numpy as np

_T, _D, _R, _H, _K = 12, 32, 12, 83, 4
_I, _J = np.triu_indices(_T)
_U = len(_I)
_C = _T * _K


def init(seed):
    rng = np.random.default_rng(seed)

    def weight(m, n, factor):
        return rng.normal(0, factor, (m, n)).astype(np.float32)

    f = 2*_U + _T*_R
    return [weight(_D, _R, _R**-.5), weight(f, _H, 1.7*f**-.5),
            np.zeros(_H, 'f'), weight(_H, _C+_D, .24*_H**-.5),
            np.zeros(_C+_D, 'f'), weight((_K-1)*_D, _D, .65*_D**-.5)]


def train_mac():
    # Girdi sabit. Öğrenilen Gram için iki geri çarpım, simetriyle birleştirilir.
    return (_T*_T*_D + 2*_T*_D*_R + 2*_T*_T*_R
            + (5*_U + 3*_T*_R)*_H + 3*_H*(_C+_D)
            + 2*_K*_T*_D + 3*(_K-1)*_D*_D)


def forward(p, x):
    P, F, fb, G, gb, V = p
    n = len(x)
    # Özgün ve öğrenilmiş benzerliklerin üçgensel kısmını oku.
    z = x @ P
    a = (x @ x.swapaxes(1, 2))[:, _I, _J]
    b = (z @ z.swapaxes(1, 2))[:, _I, _J]
    v = np.concatenate((a, b, z.reshape(n, -1)), axis=1)
    h = np.tanh(v @ F + fb)
    q = h @ G + gb
    # İşaretli katsayılar bastırmayı ve güçlendirmeyi öğrenir.
    r = q[:, :_C].reshape(n, _K, _T) @ x
    m = np.ascontiguousarray(r[:, 1:].reshape(n, -1))
    y = r[:, 0] + m @ V + q[:, _C:]
    return y, (x, z, v, h, m)


def backward(p, cache, dy):
    P, F, fb, G, gb, V = p
    x, z, v, h, m = cache
    n = len(x)
    dV = m.T @ dy
    dr = np.concatenate((dy, dy @ V.T), axis=1).reshape(n, _K, _D)
    dq = np.concatenate(((dr @ x.swapaxes(1, 2)).reshape(n, _C), dy), axis=1)
    dh = (dq @ G.T)*(1-h*h)
    # Ham benzerliklerin girdi türevine gereksinim yok.
    dv = dh @ F[_U:].T
    db = np.zeros((n, _T, _T), dtype=dv.dtype)
    db[:, _I, _J] = dv[:, :_U]
    dz = (db + db.swapaxes(1, 2)) @ z + dv[:, _U:].reshape(z.shape)
    dP = x.reshape(-1, _D).T @ dz.reshape(-1, _R)
    return [dP, v.T @ dh, dh.sum(0), h.T @ dq, dq.sum(0), dV]
