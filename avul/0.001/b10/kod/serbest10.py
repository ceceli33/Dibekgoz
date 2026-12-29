"""REV10. İki taraftaki temsil yoğunluğunu dengeleyen açık ilişki okuması."""
import numpy as np


def _unit(x):
    x=np.asarray(x,dtype=np.float64)
    if not np.isfinite(x).all():
        raise ValueError('Sonlu etkinlik gerekli')
    return x/np.maximum(np.sqrt((x*x).sum(-1,keepdims=True)),1.e-12)


def _dist(a,b):
    return np.maximum(0.,(a*a).sum(2)[:,:,None]+(b*b).sum(2)[:,None,:]-2*(a@b.transpose(0,2,1)))


def _scale(a):
    # Sıralı log mesafelerde en küçük iki grup içi varyans.
    i,j=np.triu_indices(a.shape[-1],1)
    data=np.sort(np.log(np.maximum(a[:,i,j],1.e-5)),axis=1)
    count=data.shape[-1]
    nx=np.arange(1,count)
    cs=data.cumsum(1)
    lo=cs[:,:-1]/nx
    hi=(cs[:,[-1]]-cs[:,:-1])/(count-nx)
    merit=nx*(count-nx)*(hi-lo)**2
    cut=merit.argmax(1)
    mid=.5*(lo+hi)[np.arange(len(a)),cut]
    return np.exp(mid)[:,None,None]


def _affinity(distance,scale):
    return 1./(1.+(distance/scale)**3)



def _distribution(values):
    return values / np.maximum(values.sum(-1, keepdims=True), 1.e-200)


def _evidence(A,B):
    support = A @ B
    return (support / np.maximum(support.max(-1, keepdims=True), 1.e-200)) ** 3


def _weights(ax,ay):
    # Birbirine yakın kayıtlar aynı bölgenin kütlesini paylaşır.
    source = _distribution(1. / ax.sum(-1))
    target = _distribution(1. / ay.sum(-1))
    E = _evidence(ax,ay)
    potential = target
    # Kaynak kütlesi sabit, değer tarafındaki yoğunluk kısıtı gevşek.
    # Yalnız geçmiş eşleşmelerle sekiz güncelleme. Sorgu bu hesaba girmez.
    for _ in range(8):
        normalizer = (E @ potential[:,:,None]).squeeze(-1)
        source_scale = source / np.maximum(normalizer, 1.e-100)
        received = (source_scale[:,None,:] @ E).squeeze(1)
        potential = target / np.sqrt(np.maximum(received, 1.e-100))
    return potential


def predict(k,v,q):
    """12 açık kayıt, ayrı ayrı çözülen T sorgu, çıktı B × T × 32."""
    x,y,u=map(_unit,(k,v,q))
    if (x.ndim!=3 or x.shape[1:]!=(12,32) or x.shape!=y.shape or
            u.ndim!=3 or len(x)!=len(u) or u.shape[2]!=32):
        raise ValueError('B × 12 × 32 ve B × T × 32 etkinlik bekleniyor')
    # Yalnız sayısal toplama sırasını sabitle.
    ix=np.lexsort(np.moveaxis(np.concatenate([x,y],axis=-1),-1,0),axis=-1)
    rows=np.arange(len(x))[:,None]
    x,y=x[rows,ix],y[rows,ix]
    dx,dy=_dist(x,x),_dist(y,y)
    sx=_scale(dx)
    ax,ay=_affinity(dx,sx),_affinity(dy,_scale(dy))
    potential = _weights(ax,ay)
    ask = _affinity(_dist(u,x),sx)
    plan = _distribution(_evidence(ask,ay) * potential[:,None,:])
    return (plan @ y).astype(np.float32)
