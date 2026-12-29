"""İlk Öğrenci REV7. Bir gecikmeden sonra kullanılacak dört çağrışımı seçme.

Seçici yalnız 12 gözlemdeki ipucu ve izleri görür. İpucunu ve onunla
gelen sonraki görünümü yalnız öngörü kaybı kullanır. Değerlendirmede
select ve recall arasında içerik taşımak için gizli bir tampon yoktur.
"""
from itertools import combinations
import numpy as np

_F = np.float32
_I, _J = np.triu_indices(12, 1)
_SETS = np.array(list(combinations(range(12), 4)))
_IN = np.zeros((len(_SETS), 12), dtype=_F)
_IN[np.arange(len(_SETS))[:, None], _SETS] = 1
_PAIR = _IN[:, _I]*_IN[:, _J]
_EDGE = (np.eye(12, dtype=_F)[_I]+np.eye(12, dtype=_F)[_J])
_POOL = _EDGE.T/np.sqrt(_F(11))
_MAP = np.concatenate((_IN, _PAIR), axis=1)
for _a in (_SETS, _IN, _PAIR, _EDGE, _POOL, _MAP):
    _a.setflags(write=False)


def _unit(x):
    a = np.asarray(x, dtype=_F)
    return a/np.maximum(1.e-8, np.sqrt((a*a).sum(-1, keepdims=True)))


def _prob(x):
    p = np.exp(x-x.max(-1, keepdims=True))
    return p/p.sum(-1, keepdims=True)


def _check(k, v, q=None):
    if (k.ndim != 3 or k.shape[-1] != 32 or v.shape != k.shape
            or not 1 <= k.shape[1] <= 12):
        raise ValueError('Beklenen etkinlik dizisi (B, 1..12, 32).')
    if q is not None and (q.ndim != 3 or q.shape[0] != k.shape[0]
                          or q.shape[2] != 32 or not q.shape[1]):
        raise ValueError('Beklenen sorgu dizisi (B, Q, 32).')


class LongMemory:
    """Dört eşleşmenin ortak seçim puanını ve çağrımın keskinliğini öğrenir."""

    def __init__(self, seed):
        rng = np.random.default_rng(seed)

        def w(i,j):
            return (rng.normal(size=(i,j))/np.sqrt(i)).astype(_F)

        # Bir düğüm kaydı, bir kenar iki kayıt arasındaki içerik ilişkisini taşır.
        d = 12
        self._p = [w(5,d), np.zeros(d, _F), w(d,d), np.zeros(d, _F),
                   w(d,8), np.zeros(8, _F), w(8,1), w(d,1),
                   np.array([-1.8], _F)]
        self._m = [np.zeros_like(p) for p in self._p]
        self._v = [np.zeros_like(p) for p in self._p]
        self._t = 0

    def parameters(self):
        return list(self._p)

    def _sharpness(self):
        # Sınırlı ters sıcaklık. Üstel hesaplar Float32 sınırında kalır.
        p = 1/(1+np.exp(-self._p[-1][0]))
        return _F(24*p), _F(24*p*(1-p))

    def _score(self, x, y):
        _check(x, y)
        if x.shape[1] != 12:
            raise ValueError('Seçici 12 çift bekliyor.')
        a,b,c,d,e,f,g,h,_ = self._p
        xx = (x @ x.transpose(0,2,1))[:, _I, _J]
        yy = (y @ y.transpose(0,2,1))[:, _I, _J]
        edge = np.stack([xx,yy,xx*xx,yy*yy,xx*yy], -1).reshape(-1,5)
        u = np.tanh(edge @ a+b)
        v = np.tanh(u @ c+d)
        pooled = (_POOL @ v.reshape(len(x),66,-1)).reshape(-1,v.shape[-1])
        node = np.tanh(pooled @ e+f)
        coeff = np.concatenate([(node @ g).reshape(len(x),12),
                                (v @ h).reshape(len(x),66)], axis=1)
        return coeff @ _MAP.T, (edge,u,v,pooled,node)

    def select(self, x, y):
        """Yalnız geçmiş. Her satırda dört ayrı indeks, kronolojik sırada."""
        logits,_ = self._score(_unit(x),_unit(y))
        return _SETS[logits.argmax(1)]

    def recall(self, k, v, q):
        """Kalıcı kayıtlardan yeni ipucu için beklenen birim W etkinliği."""
        _check(k,v,q)
        beta = self._sharpness()[0]
        sim = _unit(q) @ _unit(k).transpose(0,2,1)
        return _prob(beta*sim) @ _unit(v)

    def _errors(self, x, y, q, z):
        # Her kümenin gerçek çağrım hatası. Toplamı hızlandırmak için
        # ||Σ p_i y_i||² ifadesinin köşegen ve çift terimlerini aç.
        beta, db = self._sharpness()
        sim = (q @ x.transpose(0,2,1)).reshape(-1,12)
        hit = (z @ y.transpose(0,2,1)).reshape(-1,12)
        yy = y @ y.transpose(0,2,1)
        scale = np.exp(beta*sim)
        slope = scale*sim
        cross = 2*(scale[:,_I]*scale[:,_J])*np.repeat(yy[:,_I,_J],len(q[0]),axis=0)
        sq = scale*scale*np.repeat(np.sum(y*y,axis=2),len(q[0]),axis=0)
        norm = np.ascontiguousarray(np.concatenate([sq,cross],axis=1))
        dnorm = np.ascontiguousarray(np.concatenate([2*sq*sim,cross*(sim[:,_I]+sim[:,_J])],axis=1))
        den = scale @ _IN.T
        proj = ((scale*hit) @ _IN.T)/den
        mag = ((norm @ _MAP.T)/den)/den
        loss = .5*(mag+(z*z).sum(2).reshape(-1,1))-proj
        # Geri çağırma keskinliğine göre türev.
        grad = (.5*(dnorm @ _MAP.T)/den
                -(slope*hit) @ _IN.T+(proj-mag)*(slope @ _IN.T))/den
        form = (len(q),q.shape[1],len(_SETS))
        return loss.reshape(form).mean(1), db*grad.reshape(form).mean(1)

    def _loss_grad(self, x, y, q, z):
        x,y = _unit(x), _unit(y)
        scores, cache = self._score(x,y)
        probs = _prob(scores)
        # Gecikmiş ipucu ve karşılığı ilk kez burada kullanılır.
        _check(x,y,q)
        if q.shape != z.shape:
            raise ValueError('İpucu ve gelecek duyumun boyutları farklı.')
        losses, slopes = self._errors(x,y,_unit(q),_unit(z))
        total = (probs*losses).sum(1,keepdims=True)
        ds = (probs*(losses-total)/len(x)) @ _MAP
        dn = ds[:,:12].reshape(-1,1)
        dp = ds[:,12:].reshape(-1,1)
        temp_grad = np.array([(probs*slopes).sum()/len(x)],_F)
        edge,u,v,pool,node = cache
        a,b,c,d,e,f,g,h,_ = self._p
        da = (dn @ g.T)*(1-node*node)
        de = (da @ e.T).reshape(len(x),12,-1)
        dv = (dp @ h.T + (_POOL.T @ de).reshape(v.shape))*(1-v*v)
        du = (dv @ c.T)*(1-u*u)
        grads = [edge.T @ du, du.sum(0), u.T @ dv, dv.sum(0), pool.T @ da,
                 da.sum(0), node.T @ dn, v.T @ dp, temp_grad]
        return float(total.mean()), grads

    def update(self, x, y, q, z):
        loss, grads = self._loss_grad(x,y,q,z)
        self._t += 1
        for param,m,v,d in zip(self._p,self._m,self._v,grads):
            m *= .9
            m += .1*d
            v *= .999
            v += .001*d*d
            param -= .018*(m/(1-.9**self._t))/(np.sqrt(v/(1-.999**self._t))+1.e-7)
        return loss
