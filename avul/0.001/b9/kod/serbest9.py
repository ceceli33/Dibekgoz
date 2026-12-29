"""REV9. İpucu ve sonuç uzaylarında ayrı yoğunluklarla yerel ilişki kestirimi."""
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


def _project(x,y,values,mask):
    # Sütunu gizlenmiş çift destek veremez veya çıktı olarak önerilemez.
    local=(x*mask)@y
    global_mass=np.maximum(mask@y,1.e-12)
    # Her yoğunlaşma olduğu kadar birden fazla çizimle temsil edilir.
    # Aynı ilişkiyi üç farklı genel sıklık etkisi ile değerlendir.
    local=local/np.maximum(local.max(-1,keepdims=True),1.e-200)
    votes=mask*local**3
    weights=np.stack((votes/global_mass,votes/np.sqrt(global_mass),votes),axis=1)
    weights/=np.maximum(weights.sum(-1,keepdims=True),1.e-100)
    return weights@values[:,None]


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
    # Ölçekler tüm açık gözlemlerden, üç okumanın göreli tahmin uyumu
    # diğer 11 çiftin değerlerinden gelir. Haricî sorgu bu hesaba girmez.
    hold=1.-np.eye(x.shape[1])[None]
    yhat=_project(ax,ay,y,hold)
    mismatch=((yhat-y[:,None])**2).sum((-1,-2))
    mixing=np.exp(-.5*(mismatch-mismatch.min(1,keepdims=True)))
    mixing/=mixing.sum(1,keepdims=True)
    open_x=_affinity(_dist(u,x),sx)
    estimates=_project(open_x,ay,y,np.ones((1,1,12)))
    return (mixing[:,:,None,None]*estimates).sum(1).astype('f')
