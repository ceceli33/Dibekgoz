"""İki başlı tek Transformer kodlayıcı katmanı, sonraki etkinliği tahmin eder."""
import numpy as np

T,D,M,H,F = 12,32,16,2,32
K = M // H


def init(seed):
    r = np.random.default_rng(seed)
    def w(n,m):
        return (r.standard_normal((n,m))*np.sqrt(2./(n+m))).astype('f')
    def z(n):
        return np.zeros(n,'f')
    def norm():
        return [np.ones(M,'f'),z(M)]
    return [w(D,M),z(M),r.normal(0,.09,(T,M)).astype('f'),
            *norm(),np.concatenate([w(M,M) for _ in range(3)],axis=1),z(3*M),
            w(M,M),z(M),*norm(),w(M,F),z(F),w(F,M),z(M),*norm(),w(T*M,D),z(D)]


def _ln(x,g,b):
    x = x - x.mean(-1,keepdims=True)
    inv = 1/np.sqrt((x*x).mean(-1,keepdims=True)+1.e-5)
    a = x*inv
    return a*g+b,(a,inv,g)


def _lnback(saved,d):
    a,inv,g = saved
    grad = [(d*a).sum(axis=0),d.sum(axis=0)]
    h = d*g
    dx = (h-h.mean(-1,keepdims=True)-a*(h*a).mean(-1,keepdims=True))*inv
    return dx,grad


def _heads(x):
    return x.reshape(-1,T,H,K).transpose(0,2,1,3)


def _merge(x):
    return x.transpose(0,2,1,3).reshape(-1,M)


def forward(p,x):
    """Girdi B × 12 × 32. Sıfır satırları boş kabul edilir. Çıktı B × 32."""
    x = np.asarray(x)
    if x.ndim!=3 or x.shape[1:]!=(T,D):
        raise ValueError('Girdi boyutları B × 12 × 32 olmalı.')
    n = len(x)
    mask = (x!=0).any(axis=-1)
    flat = x.reshape(n*T,D)
    e = (flat@p[0]+p[1]).reshape(n,T,M)+p[2]
    a,s1 = _ln(e.reshape(-1,M),p[3],p[4])
    q,k,v = [_heads(b) for b in np.split(a@p[5]+p[6],3,axis=1)]
    s = (q@k.swapaxes(-2,-1))*np.float32(K**-.5)
    valid = mask[:,None,None,:]
    s = np.where(valid,s,-1.e9)
    mass = np.exp(s-s.max(-1,keepdims=True))*valid
    alpha = mass/np.maximum(mass.sum(-1,keepdims=True),1.e-12)
    ctx = _merge(alpha@v)
    h = e.reshape(-1,M) + (ctx@p[7]+p[8])
    b,s2 = _ln(h,p[9],p[10])
    f = np.maximum(0,b@p[11]+p[12])
    u = h + (f@p[13]+p[14])
    c,s3 = _ln(u,p[15],p[16])
    read = (c*mask.reshape(-1,1)).reshape(n,T*M)
    y = read@p[17]+p[18]
    return y,(flat,mask,a,s1,q,k,v,alpha,ctx,b,s2,f,s3,read)


def backward(p,cache,dy):
    """dy içindeki ölçeği korur, parametrelerin toplam türevini verir."""
    flat,mask,a,s1,q,k,v,alpha,ctx,b,s2,f,s3,read = cache
    dp = [None]*len(p)
    def affine(j,x,delta):
        dp[j] = x.T@delta
        dp[j+1] = delta.sum(axis=0)
        return delta@p[j].T
    dc = affine(17,read,dy).reshape(-1,M)*mask.reshape(-1,1)
    du,dp[15:17] = _lnback(s3,dc)
    df = affine(13,f,du)*(f>0)
    db = affine(11,b,df)
    dh,dp[9:11] = _lnback(s2,db)
    dh += du
    dctx = _heads(affine(7,ctx,dh))
    dv = alpha.swapaxes(-2,-1)@dctx
    dw = dctx@v.swapaxes(-2,-1)
    ds = alpha*(dw-(dw*alpha).sum(-1,keepdims=True))*np.float32(K**-.5)
    dq = ds@k
    dk = ds.swapaxes(-2,-1)@q
    da = affine(5,a,np.concatenate([_merge(t) for t in (dq,dk,dv)],axis=1))
    de,dp[3:5] = _lnback(s1,da)
    de += dh
    dp[2] = de.reshape(-1,T,M).sum(axis=0)
    dp[0] = flat.T@de
    dp[1] = de.sum(axis=0)
    return dp


def forward_mac():
    return T*D*M + 3*T*M*M + 2*T*T*M + T*M*M + 2*T*M*F + T*M*D


def train_mac():
    # İlk katmanın girdisi sabit olduğu için onun gradyanı hesaplanmaz.
    return 3*forward_mac() - T*D*M


if __name__=='__main__':
    r = np.random.default_rng(312)
    x = r.normal(size=(6,T,D))
    x[0,:5] = 0
    x[1,:] = 0
    x[2,:11] = 0
    p = [a.astype('d') for a in init(42)]
    dy = r.normal(size=(len(x),D))
    y,c = forward(p,x)
    gradients = backward(p,c,dy)
    assert np.isfinite(y).all()
    diffs = []
    for a,g in zip(p,gradients,strict=True):
        assert g.shape==a.shape and np.isfinite(g).all()
        for _ in range(3):
            eps = 2.e-6
            v = r.normal(size=a.shape)
            v /= np.linalg.norm(v)
            old = a.copy()
            a[...] = old+eps*v
            right = forward(p,x)[0]
            a[...] = old-eps*v
            left = forward(p,x)[0]
            a[...] = old
            manual = (g*v).sum()
            numeric = np.sum((right-left)*dy)/(2*eps)
            diffs.append(abs(numeric-manual)/max(1.,abs(manual),abs(numeric)))
    assert max(diffs)<1.e-6
    p = init(42)
    y,c = forward(p,x.astype('f'))
    g = backward(p,c,dy.astype('f'))
    assert all(v.dtype==np.float32 and np.isfinite(v).all() for v in [y,*g])
    assert np.allclose(forward(p,x[::-1].astype('f'))[0][::-1],y,atol=2.e-6)
    print(len(diffs),max(diffs),sum(a.size for a in p),forward_mac(),train_mac())
