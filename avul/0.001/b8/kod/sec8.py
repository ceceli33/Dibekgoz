"""REV8 · Kayıt içeriğini ve sayısını birlikte seçme. Adaylar 1–12 kayıt.
Eğitimde geri çağırımın tahmin hatası ve her kaydın bedeli kullanılır.
Sınavda seçici sadece geçmişi, okuyucu sadece seçilmiş içerik ve ipucunu alır.
"""
import numpy as np

_F = np.float32
_I,_J = np.triu_indices(12,1)
_BITS = np.arange(1,4096,dtype='i')[:,None]
_SETS = (_BITS & (1<<np.arange(12)) != 0)
_COST = (_SETS.sum(1)*.012).astype(_F)
_MAP = np.ascontiguousarray(np.concatenate(
    [_SETS,_SETS[:,_I]&_SETS[:,_J]],axis=1),dtype=_F)
_E = np.eye(12,dtype=_F)
_POOL = np.ascontiguousarray((_E[_I]+_E[_J]).T/np.sqrt(_F(11)))
for _a in (_SETS,_COST,_MAP,_POOL):
    _a.setflags(write=False)


def _unit(x):
    x = np.asarray(x,dtype=_F)
    return x/np.maximum(1.e-8,np.sqrt((x*x).sum(-1,keepdims=True)))


def _check(k,v):
    if k.ndim!=3 or k.shape!=v.shape or k.shape[-1]!=32 or not 1<=k.shape[1]<=12:
        raise ValueError('Kayıt boyutu B × 1..12 × 32 olmalı.')


class Sec:
    def __init__(self,seed):
        r = np.random.default_rng(seed)
        def rand(a,b):
            return (r.standard_normal((a,b))/np.sqrt(a)).astype(_F)
        def zero(n):
            return np.zeros(n,_F)
        self._p = [rand(5,12),zero(12),rand(12,12),zero(12),rand(12,8),zero(8),
                   rand(8,1)*.08,rand(12,1)*.08,zero(1),np.array([-1.8],_F)]
        self._rng = r

    def weights(self):
        """Tüm eğitilmiş diziler. Geri yüklemede yerinde kopyalama yeterli."""
        return list(self._p)

    def _beta(self):
        p = 1/(1+np.exp(-self._p[-1][0]))
        return _F(24*p),_F(24*p*(1-p))

    def _score(self,x,y):
        a,b,c,d,e,f,g,h,j,_ = self._p
        xx = (x @ x.transpose(0,2,1))[:,_I,_J]
        yy = (y @ y.transpose(0,2,1))[:,_I,_J]
        edge = np.stack([xx,yy,xx*xx,yy*yy,xx*yy],-1).reshape(-1,5)
        u = np.tanh(edge @ a+b)
        v = np.tanh(u @ c+d)
        pool = (_POOL @ v.reshape(len(x),66,-1)).reshape(-1,v.shape[-1])
        node = np.tanh(pool @ e+f)
        coeff = np.concatenate([(node @ g+j).reshape(len(x),12),
                                (v @ h).reshape(len(x),66)],axis=1)
        return coeff @ _MAP.T,(edge,u,v,pool,node)

    def select(self,k,v):
        _check(k,v)
        if k.shape[1]!=12:
            raise ValueError('Seçici tam 12 geçici kayıt bekliyor.')
        out = np.empty(k.shape[:2],dtype=bool)
        for i in range(0,len(k),256):
            ix = slice(i,i+256)
            scores,_ = self._score(_unit(k[ix]),_unit(v[ix]))
            out[ix] = _SETS[scores.argmax(1)]
        return out

    def recall(self,k,v,mask,q):
        _check(k,v)
        mask = np.asarray(mask,dtype=bool)
        if mask.shape!=k.shape[:2] or not mask.any(1).all():
            raise ValueError('Her satırda en az bir açık kayıt olmalı.')
        if q.ndim!=3 or q.shape[0]!=len(k) or q.shape[-1]!=32:
            raise ValueError('Sorgu B × T × 32 olmalı.')
        # Etkin olmayan kayıtları herhangi bir aritmetikten önce dışarıda bırak.
        x = np.where(mask[:,:,None],k,0)
        y = np.where(mask[:,:,None],v,0)
        # Sıraya bağlı Float32 toplama farklarını önleyen sayısal düzen.
        raw = np.concatenate([x,y,mask[:,:,None]],axis=2)
        ix = np.lexsort(raw.transpose(2,0,1),axis=-1)
        row = np.arange(len(k))[:,None]
        x,y,ok = _unit(x[row,ix]),_unit(y[row,ix]),mask[row,ix]
        sim = _unit(q) @ x.transpose(0,2,1)
        score = np.where(ok[:,None,:],self._beta()[0]*sim,-np.inf)
        w = np.exp(score-score.max(2,keepdims=True))
        return (w/w.sum(2,keepdims=True)) @ y

    def _sample(self,scores,n):
        # Ayrı örnekler. Eğitimde hiçbir kayıt sayısına kota uygulanmaz.
        p = np.exp(scores-scores.max(axis=1,keepdims=True))
        cumul = np.cumsum(p,axis=1,dtype='d')
        u = self._rng.random((len(p),n))*cumul[:,-1:]
        return np.stack([np.searchsorted(c,t,side='right') for c,t in zip(cumul,u)])

    def _errors(self,x,y,q,z,sampled):
        # Her çekilmiş adayın iz tahmini ve keskinlik türevi.
        beta,db = self._beta()
        sim = q @ x.transpose(0,2,1)
        chosen = _MAP[sampled,:12]
        # Ölçek pozitif. Ortak çarpan 1−kosinüste sadeleşir.
        raw = np.exp(beta*sim)
        nk = chosen[:,None,:,:]*raw[:,:,None,:]
        den = nk.sum(-1,keepdims=True)
        nk /= den
        vec = nk @ y[:,None,:,:]
        dvec = (nk*sim[:,:,None,:]) @ y[:,None,:,:]
        target = z[:,:,None,:]
        h = np.maximum(1.e-8,np.sqrt((vec*vec).sum(-1)))
        cos = (vec*target).sum(-1)/h
        # Normalize edilmiş çağrımın türevinde ortak yöndeki değişim iptal olur.
        change = (cos*(vec*dvec).sum(-1)/h-(target*dvec).sum(-1))/h
        return 1-cos.mean(1)+_COST[sampled],db*change.mean(1)

    def _loss(self,k,v,q,z):
        x,y = _unit(k),_unit(v)
        score,cache = self._score(x,y)
        sel = self._sample(score,24)
        # Geleceğin ilk görüldüğü yer. Seçim aşamasına geri beslenmez.
        loss,slope = self._errors(x,y,_unit(q),_unit(z),sel)
        # Skor türevi için diğer örneklerden gelen ortalama ile merkezle.
        coef = (loss-loss.mean(axis=1,keepdims=True))/(len(k)*(sel.shape[1]-1))
        ds = np.einsum('bm,bmj->bj',coef,_MAP[sel])
        dn,dp = ds[:,:12].reshape(-1,1),ds[:,12:].reshape(-1,1)
        edge,u,v,pool,node = cache
        a,b,c,d,e,f,g,h,j,_ = self._p
        dz = (dn @ g.T)*(1-node*node)
        de = (dz @ e.T).reshape(len(x),12,-1)
        dv = (dp @ h.T + (_POOL.T @ de).reshape(v.shape))*(1-v*v)
        du = (dv @ c.T)*(1-u*u)
        grads = [edge.T @ du,du.sum(0),u.T @ dv,dv.sum(0),pool.T @ dz,
                 dz.sum(0),node.T @ dn,v.T @ dp,dn.sum(0),
                 np.array([slope.mean()],_F)]
        return float(loss.mean()),grads

    def fit(self,k,v,q,z):
        _check(k,v)
        if k.shape[1]!=12 or not len(k) or q.shape!=z.shape or q.ndim!=3 or q.shape[0]!=len(k) or q.shape[2]!=32:
            raise ValueError('Geçmiş ve gelecek boyutlarını denetleyin.')
        m = [np.zeros_like(a) for a in self._p]
        h = [np.zeros_like(a) for a in self._p]
        order = self._rng.permutation(len(k))
        losses = []
        for t,start in enumerate(range(0,len(k),96),1):
            row = order[start:start+96]
            loss,grads = self._loss(k[row],v[row],q[row],z[row])
            losses.append(loss)
            for w,u,d,g in zip(self._p,m,h,grads):
                u *= .9
                u += .1*g
                d *= .999
                d += .001*g*g
                w -= .012*(u/(1-.9**t))/(np.sqrt(d/(1-.999**t))+1.e-7)
        return float(np.mean(losses))
