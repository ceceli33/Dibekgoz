"""Sonraki duyumu öngören ortak yönlerde geçmiş gözlemleri karşılaştırma."""
import numpy as np

_W = 8

def _unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.e-8)

def _obs(obs):
    x = np.asarray(obs, dtype='f')
    if x.ndim != 3 or min(x.shape) < 1 or x.shape[-1] != 32 or not np.isfinite(x).all():
        raise ValueError('Sonlu, boş olmayan N × T × 32 etkinlik dizisi bekleniyor.')
    return _unit(x)

def _space(x):
    # Zaman gecikmeli korelasyon. Değerleri ardışık duyum çiftlerinden öğren.
    a, b = [v.reshape(-1, 32).astype('d') for v in (x[:, :-1], x[:, 1:])]
    mean = a.mean(0)
    a -= mean
    b -= mean
    c = a.T @ a / len(a)
    h = a.T @ b / len(a)
    d, q = np.linalg.eigh(c + np.eye(32) * 1.e-5)
    w = (q / np.sqrt(d)) @ q.T
    lam, rot = np.linalg.eigh(w @ ((h+h.T)*.5) @ w)
    scale = w @ (rot * np.abs(lam))
    return [mean.astype('f'), scale.astype('f')]

def _group(x, mean, scale):
    # Her bellek öğesinin ilişkileri hem özgün hem de öngörücü uzayda ölçülür.
    n,t,d = x.shape
    z = _unit((x-mean) @ scale)
    val = np.concatenate([x,z], axis=2)
    v = np.pad(val, ((0,0),(_W-1,0),(0,0)))
    window = np.lib.stride_tricks.sliding_window_view(v, _W, axis=1)
    past = np.ascontiguousarray(window.reshape(n*t,2*d,_W).transpose(0,2,1))
    raw, learned = np.split(past,2,axis=2)
    valid = np.tile(np.arange(t)[:,None] >= np.arange(_W-1,-1,-1), (n,1))
    f = np.concatenate([raw @ raw.swapaxes(1,2), learned @ learned.swapaxes(1,2)],axis=2)
    return f, raw, valid

def _read(p, f, m):
    w,b,v,r = p
    hidden = np.tanh((f.reshape(-1,2*_W) @ w + b))
    logits = (hidden @ v).reshape(-1,_W) + r
    logits = np.where(m, logits, -np.inf)
    mix = np.exp(logits - logits.max(axis=1,keepdims=True))
    mix /= mix.sum(axis=1, keepdims=True)
    return hidden, mix

def fit(obs, seed):
    x = _obs(obs)
    if x.shape[1] < 2:raise ValueError('Öğrenmek için ardışık duyumlar gerekir.')
    rng = np.random.default_rng(seed)
    space = _space(x)
    f,raw,valid = _group(x[:,:-1], *space)
    y = x[:,1:].reshape(-1,32)
    p = [rng.normal(0,.26,(2*_W,20)).astype('f'), np.zeros(20,'f'),
         rng.normal(0,.18,(20,1)).astype('f'),np.zeros(_W,'f')]
    m1,m2 = [[np.zeros_like(a) for a in p] for _ in range(2)]
    step = 0
    for epoch in range(8):
        perm = rng.permutation(len(y))
        for start in range(0,len(y),512):
            step += 1
            ix = perm[start:start+512]
            features, values = f[ix],raw[ix]
            h,alpha = _read(p,features,valid[ix])
            out = (alpha[:,None,:] @ values)[:,0,:]
            norm = np.maximum(1.e-6,np.linalg.norm(out,axis=1,keepdims=True))
            pred = out/norm
            delta = (pred * (pred*y[ix]).sum(axis=1,keepdims=True) - y[ix]) / (norm*len(ix))
            ds = (values @ delta[:,:,None])[:,:,0]
            ds = alpha*(ds - (alpha*ds).sum(axis=1,keepdims=True))
            dh = (ds.reshape(-1,1) @ p[2].T)*(1-h*h)
            gs = (features.reshape(-1,2*_W).T @ dh, dh.sum(0),
                  h.T @ ds.reshape(-1,1), ds.sum(0))
            lr = .012 * np.sqrt(1-.999**step)/(1-.9**step)
            for u,g,a,b in zip(p,gs,m1,m2):
                a *= .9
                a += .1*g
                b *= .999
                b += .001*g*g
                u -= lr*a/(np.sqrt(b)+1.e-8)
    return space+p

def predict(p, obs):
    x = _obs(obs)
    f,raw,valid = _group(x,*p[:2])
    _,alpha = _read(p[2:],f,valid)
    return ((alpha[:,None,:] @ raw)[:,0,:]).reshape(x.shape)
