"""REV8 · Geçmişten ölçek kestirimi ve geometrik ortanca.
Sorgu başına yalnız o sorgu ve bölümün on iki gözlem çifti kullanılır.
"""
import numpy as np


def _normalize(x):
    a=np.ascontiguousarray(x,dtype=np.float64)
    if not np.isfinite(a).all():
        raise ValueError('Etkinlikler sonlu olmalı.')
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)


def _sq(x,y):
    diff=x[:,:,None,:]-y[:,None,:,:]
    return (diff*diff).sum(axis=-1)


def _prob(logits):
    heat=np.exp(logits-logits.max(axis=-1,keepdims=True))
    return heat/heat.sum(axis=-1,keepdims=True)


def _fit_scale(k,v):
    """Her çift sırayla dışarıda kalır. Ölçek seçimi gerçek sorguyu görmez."""
    dist=_sq(k,k)
    target=np.sqrt(_sq(v,v))
    # Tek bir ortak ölçek için gözlenmiş komşu uzaklıklarını kullan.
    scales=np.maximum(np.sort(dist,axis=-1)[:,:,1:].mean(axis=1),1.e-12)
    scales=np.concatenate((scales,np.full((len(k),1),np.inf)),axis=1)
    z=-dist[:,None]/scales[:,:,None,None]
    diagonal=np.arange(k.shape[1])
    z[:,:,diagonal,diagonal]=-np.inf
    p=_prob(z)
    # Dışarıda kalan noktaya beklenen uzaklık eksi dağılımın iç uzaklığının yarısı.
    a=(p*target[:,None]).sum(-1)
    b=(p*(p@target[:,None])).sum(-1)
    loss=(a-.5*b).mean(-1)
    return scales[np.arange(len(k)),loss.argmin(1)]


def predict(k,v,q):
    """[B,12,32] çiftler ve [B,T,32] sorgular → [B,T,32] tahmin."""
    x,y,u=map(_normalize,(k,v,q))
    if (x.ndim!=3 or x.shape!=y.shape or x.shape[1:]!=(12,32)
            or u.ndim!=3 or len(x)!=len(u) or u.shape[-1]!=32):
        raise ValueError('12 çift, aynı bölüm sayısı ve 32 bileşen gerekli.')
    # Toplama sırasını sabitle. Yalnız kayan nokta hesabının yinelenebilirliği içindir.
    order=np.lexsort(np.moveaxis(np.concatenate([x,y],axis=-1),-1,0),axis=-1)
    rows=np.arange(len(x))[:,None]
    x,y=x[rows,order],y[rows,order]
    scale=_fit_scale(x,y)
    mass=_prob(-_sq(u,x)/scale[:,None,None])
    center=np.einsum('bti,bid->btd',mass,y)
    # Ağırlıklı geometrik ortanca için yumuşatılmış Weiszfeld yinelemesi.
    for _ in range(20):
        weight=mass/np.sqrt(_sq(center,y)+1.e-12)
        weight/=weight.sum(-1,keepdims=True)
        center=np.einsum('bti,bid->btd',weight,y)
    return center.astype(np.float32)
