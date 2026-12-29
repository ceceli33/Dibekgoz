"""REV8. Ortak duyusal tahmin, beklenen hata ve ek bakış değeri.
Yalnız açık etkinlikler. Gizli kimlik, gürültü oranı veya yanıt kullanılmaz.
"""
import numpy as np

_T = 7
_COST = .015
_F = np.float32
_A = 21
_R = 57
_Z = 40


def _unit(v):
    return v / np.sqrt(np.maximum((v * v).sum(-1, keepdims=True), 1.e-14))


def _dot(v, w):
    return (v*w).sum(-1)


def _product(a, b):
    # Her satıra aynı işlem sırasını uygula. Küçük tensörler kullanılır.
    return np.einsum('ij,jk->ik', a, b, optimize=False)


def _attention(u, weights, teach=False):
    b,t,d=u.shape
    W,c,Y,q,L=weights
    sim=np.einsum('bik,bjk->bij',u,u)
    local=np.sort(sim,axis=-1)
    x=np.zeros((b,t,_A),dtype=_F)
    x[:,:,:t]=local
    x[:,:,_T:_T+t]=local.mean(1,keepdims=True)
    x[:,:,2*_T:2*_T+t]=1.
    x=x.reshape(-1,_A)
    mul=np.matmul if teach else _product
    a=np.tanh(mul(x,W)+c)
    h=np.tanh(mul(a,Y)+q)
    logits=mul(h,L).reshape(b,t)
    p=np.exp(logits-logits.max(1,keepdims=True))
    p/=p.sum(1,keepdims=True)
    mean=np.einsum('bt,btd->bd',p,u)
    length=np.sqrt(np.maximum((mean*mean).sum(1,keepdims=True),1.e-14))
    return mean/length,p,length,sim,(x,a,h)


def _grad(u,target,weights):
    W,c,Y,q,L=weights
    pred,p,length,_,saved=_attention(u,weights,True)
    x,a,h=saved
    de=(pred*_dot(pred,target)[:,None]-target)/length
    dp=np.einsum('btd,bd->bt',u,de)
    dy=(p*(dp-_dot(dp,p)[:,None])/len(u)).reshape(-1,1)
    dh=(dy@L.T)*(1-h*h)
    da=(dh@Y.T)*(1-a*a)
    return [x.T@da,da.sum(0),a.T@dh,dh.sum(0),h.T@dy]


def _features(u,weights):
    v,p,length,sim,_=_attention(u,weights)
    b,t,_=u.shape
    f=np.zeros((b,_R),dtype=_F)
    i,j=np.triu_indices(t,1)
    f[:,:len(i)]=np.sort(sim[:,i,j],axis=1)
    f[:,21:21+t]=np.sort(sim.mean(2))
    f[:,28:28+t]=np.sort(p)
    f[:,35:35+t]=np.sort(np.einsum('btd,bd->bt',u,v))
    f[:,42:42+t]=np.sort(sim.var(2))
    # Yalnız açık gözlemlerden toplu ölçüler.
    f[:,49:]=np.column_stack((length,length**2,sim.mean((1,2)),sim.var((1,2)),
                              _dot(p,p),np.sum(p**3,axis=1),
                              np.sum(sim**2,axis=(1,2))/(t*t),
                              np.sum(sim**3,axis=(1,2))/(t*t)))
    return v,f


def _fit_linear(x, y):
    # İki çıktı ortak temsilden birlikte çözülür. Sabit terim serbesttir.
    g=x.T@x
    g.flat[::_R+_Z+2]+=len(x)*.001
    g[-1,-1]=len(x)
    return np.linalg.solve(g,x.T@y)


class Algila:
    def __init__(self,seed):
        self.seed=int(seed)
        r=np.random.default_rng(self.seed)
        def init(i,j):
            return (r.standard_normal((i,j))*i**-.5).astype(_F)
        self.att=[init(_A,24),np.zeros(24,_F),init(24,12),np.zeros(12,_F),init(12,1)]
        self.proj=init(_R,_Z)
        self.center=np.zeros((_T,_R),_F)
        self.scale=np.ones((_T,_R),_F)
        self.head=np.zeros((_T,_R+_Z+1,2),'d')

    def weights(self):
        return [*self.att,self.proj,self.center,self.scale,self.head]

    def _basis(self,f,j):
        x=(f-self.center[j])/self.scale[j]
        r=np.tanh(_product(x,self.proj))
        return np.column_stack((x,r,np.ones(len(x),_F))).astype('d')

    def fit(self,h):
        h=np.asarray(h,dtype=_F)
        if h.ndim!=3 or h.shape[1:]!=(9,32) or len(h)<16 or not np.isfinite(h).all():
            raise ValueError('En az 16 ayrı dokuz çekimlik dizi gerekli.')
        r=np.random.default_rng(479310+self.seed)
        u=_unit(h[r.permutation(len(h))])
        # Birbirinden ayrık diziler. İlk parça duyusal birleştiriciyi eğitir.
        a,b=np.split(u,[len(u)//2])
        m=[np.zeros_like(w) for w in self.att]
        v=[np.zeros_like(w) for w in self.att]
        for step in range(1,601):
            t=int(r.integers(2,8))
            batch=a[r.integers(len(a),size=192)]
            # Açık diziden sonrası yalnız hedefi belirler.
            grads=_grad(batch[:,:t],batch[:,t:].mean(1),self.att)
            lr=.004 if step<=480 else .001
            for w,mm,vv,g in zip(self.att,m,v,grads):
                mm*=.9
                mm+=.1*g
                vv*=.999
                vv+=.001*g*g
                w-=lr*(mm/(1-.9**step))/(np.sqrt(vv/(1-.999**step))+1.e-7)
        # İkinci parçada her olası uzunluk için aynı iki saklı gelecek
        # gözlem kullanılır. Bir dizinin kendi durma değerini doğrudan
        # kendisinden tahmin etmemek için iki yarı karşılıklı kestirim yapar.
        common=b[:,7:9].mean(1)
        half=len(b)//2
        for j in range(_T-1,-1,-1):
            t=j+1
            pred,f=_features(b[:,:t],self.att)
            self.center[j]=f.mean(0,dtype='d')
            self.scale[j]=np.sqrt(f.var(0,dtype='d')+.0025)
            x=self._basis(f,j)
            loss=1.-_dot(pred,common)
            risk=1.-_dot(pred,b[:,t:].mean(1))
            if t==_T:
                adv=np.zeros_like(loss)
            else:
                adv=loss-future-_COST
            y=np.column_stack([risk,adv]).astype('d')
            self.head[j]=_fit_linear(x,y)
            if t==_T:
                future=loss.copy()
            elif t>1:
                choice=np.empty(len(b),bool)
                for train,test in [(slice(None,half),slice(half,None)),(slice(half,None),slice(None,half))]:
                    coeff=_fit_linear(x[train],y[train])
                    choice[test]=x[test]@coeff[:,1]>0
                future=np.where(choice,future+_COST,loss)
        if not all(np.isfinite(w).all() for w in self.weights()):
            raise ArithmeticError('Sonlu olmayan ağırlık')
        return self

    def read(self,h):
        h=np.asarray(h,dtype=_F)
        if h.ndim!=3 or not 1<=h.shape[1]<=7 or h.shape[2]!=32:
            raise ValueError('Bir ile yedi açık 32 boyutlu etkinlik gerekli.')
        j=h.shape[1]-1
        pred,f=_features(_unit(h),self.att)
        out=_product(self._basis(f,j),self.head[j])
        risk=np.clip(out[:,0],0,2).astype(_F)
        return pred,risk,out[:,1]>0
