"""Geçmiş duyumlardan görsel ve ilişkisel benzerlikle anı çağırma."""
import numpy as np

_I, _J = np.triu_indices(12)


def _features(x):
    x = np.asarray(x, dtype='f')
    if x.ndim != 3 or x.shape[1:] != (12,32) or not np.isfinite(x).all():
        raise ValueError('Sonlu [N,12,32] beklenir.')
    gram = x @ x.swapaxes(1,2)
    return x, gram, np.ascontiguousarray(gram[:,_I,_J])


def _norms(x):
    return np.einsum('ij,ij->i',x,x)


def _read(memory, x):
    past, structure, projection, outcome = memory
    x, _, gram = _features(x)
    out = []
    for key, bank in [(x.reshape(len(x),384), past), (gram, structure)]:
        # Kareli uzaklık. Tüm konumlar aynı işlemi görür.
        dist = key @ bank.T
        dist *= -2
        dist += _norms(key)[:,None]
        dist += _norms(bank)[None,:]
        k = min(32, len(past))
        ids = np.argpartition(dist, k-1, axis=1)[:,:k]
        d = np.take_along_axis(dist,ids,axis=1)
        d -= d.min(axis=1, keepdims=True)
        scale = np.maximum(d.mean(axis=1,keepdims=True),.01)
        for sharp in (1., 8.):
            w = np.exp(-sharp*d/scale)
            w /= w.sum(axis=1, keepdims=True)
            # Eski sonucu veya onu açıklayan katsayıları yeni bağlama taşı.
            out.append(np.einsum('nk,nkd->nd',w,outcome[ids]))
            coeff = np.einsum('nk,nkt->nt',w,projection[ids])
            out.append(np.einsum('nt,ntd->nd',coeff,x))
    return np.stack(out,axis=-1)


def fit(x,z,seed):
    x,g,similar = _features(x)
    z = np.asarray(z,dtype='f')
    n = len(x)
    if n < 2 or z.shape!=(n,32) or not np.isfinite(z).all():
        raise ValueError('En az iki örnek ve sonlu [N,32] istenir.')
    # Her geçmiş anının yaşanan sonucunu açıklayan düzenlileştirilmiş ağırlık.
    proj = np.linalg.solve(g + .08*np.eye(12,dtype='f'),x @ z[:,:,None])[:,:,0]
    memory = [x.reshape(n,384).copy(),similar,proj.copy(),z.copy()]
    # Okuyucuların payını öğrenirken sorgulanan anılar bankanın dışındadır.
    ids = np.random.default_rng(seed).permutation(n)
    m = min(512,max(1,n//6))
    q, buf = ids[:m], ids[m:]
    f = _read([bank[buf] for bank in memory],x[q]).reshape(-1,8).astype('d')
    y = z[q].reshape(-1).astype('d')
    mix = np.linalg.solve(f.T@f + .01*np.eye(8),f.T@y).astype('f')
    return memory+[mix]


def predict(p,x):
    x = np.asarray(x,dtype='f')
    if not len(x):
        return np.empty((0,32),dtype='f')
    return np.concatenate([_read(p[:-1],x[j:j+256])@p[-1]
                           for j in range(0,len(x),256)],axis=0)
