"""REV10 B. Yerel tahmin, güncel uyuşmazlık, öğrenilen ortak ağırlıklar."""
import numpy as np

_H = 608
_R = 12
_PACK = (_H + 32 + 8)*_R
_RIDGE = .55

def init(batch):
    return np.zeros((batch,_PACK),'u1')

def _encode(w):
    # Güncel ağırlıklardan ortak çıktı altuzayını yeniden öğren. Tüm
    # gözlemler atılır. Sayısal işareti sabitlemek için sütun yönü seç.
    s,a=np.linalg.eigh(w.transpose(0,2,1)@w)
    a=a[:,:,-_R:]
    sign=np.take_along_axis(a,np.abs(a).argmax(1,keepdims=True),axis=1)
    a=a*np.where(sign<0,-1.,1.)
    left=w@a
    # Durum boşsa katsayılar da sıfır kalır.
    active=(s[:,-_R:]>1.e-12*s[:,-1:])[:,None,:]
    a=np.where(active,a,0.)
    left=np.where(active,left,0.)
    def pack(x):
        scale=(np.max(np.abs(x),axis=1)/127.).astype('<f4')
        raw=np.rint(x/np.maximum(1.e-30,scale[:,None,:]))
        return np.clip(raw,-127,127).astype('i1').view('u1').reshape(len(x),-1),scale.view('u1')
    return np.concatenate([*pack(left),*pack(a)],axis=1)

def _decode(state):
    if state.dtype!=np.uint8 or state.ndim!=2 or state.shape[1]!=_PACK:
        raise ValueError('Durum biçimi geçersiz.')
    def unpack(buf,n):
        scale=np.ascontiguousarray(buf[:,n*_R:]).view('<f4')
        if not np.isfinite(scale).all() or (scale<0.).any():raise ValueError('Bozuk ölçek')
        return buf[:,:n*_R].view('i1').reshape(-1,n,_R).astype('d')*scale[:,None,:]
    split=(_H+4)*_R
    return unpack(state[:,:split],_H),unpack(state[:,split:],32)

def _unit(x):
    x=np.asarray(x,dtype='d')
    if not np.isfinite(x).all():raise ValueError('Sonlu olmayan etkinlik')
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)

def _features(x,ctx):
    p=np.random.default_rng(2525000).normal(size=(64,_H//2))
    z=np.einsum('btd,df->btf',_unit(x),1.4*p[:32])
    z+=np.einsum('bd,df->bf',_unit(ctx),2.3*p[32:])[:,None,:]
    return np.concatenate([np.cos(z),np.sin(z)],axis=2)/np.sqrt(_H//2)

def _local(gram,previous,y):
    """Geçici, ipucuna özgü eski katkı ve yeni duyumun yerel saçılımı."""
    # Doğrudan gözlenmemiş bir yakınlığa negatif destek atama.
    kernel=np.maximum(gram,0.)**4
    yy=y@y.transpose(0,2,1)
    spread=(kernel*np.maximum(0.,1.-yy)).sum(-1,keepdims=True)
    spread/=np.maximum(1.e-12,kernel.sum(-1,keepdims=True))
    # Geçmiş ve yeni gözlem aynı yönü destekliyorsa ortak enerji artar.
    prior=(previous*previous).sum(-1,keepdims=True)
    joint=prior+2*np.maximum((previous*y).sum(-1,keepdims=True),0.)
    return (1.+prior)/(1.+prior+joint),_RIDGE*(1.+spread)

def write(state,k,v,ctx,mask):
    k,v,ctx,mask=map(np.asarray,(k,v,ctx,mask))
    if (k.shape!=(len(state),12,32) or v.shape!=k.shape
        or ctx.shape!=(len(state),32) or mask.shape!=k.shape[:2]
        or not np.isin(mask,(False,True)).all()):
        raise ValueError('Beklenen 12 gözlem, bir bağlam ve bir seçim maskesi.')
    l,r=_decode(state)
    w=l@r.transpose(0,2,1)
    m=mask[...,None].astype(bool)
    x0,y0=np.where(m,k,0.),np.where(m,v,0.)
    # Her satırda aynı çiftlerin yeniden sıralanması toplamayı etkilemesin.
    sort=np.lexsort(np.moveaxis(np.concatenate([x0,y0,m],axis=2),-1,0),axis=-1)
    rows=np.arange(len(w))[:,None]
    x=_features(x0[rows,sort],ctx)*m[rows,sort]
    y=_unit(y0[rows,sort])
    xt=x.transpose(0,2,1)
    p=x@w
    gram=x@xt
    remove,cost=_local(gram,p,y)
    update=np.linalg.solve(gram+cost*np.eye(12),y-remove*p)
    delta=xt@update
    result=_encode(w+delta)
    return np.where(m.any(1),result,state)

def read(state,q,ctx):
    q,ctx=map(np.asarray,(q,ctx))
    if q.ndim!=3 or len(q)!=len(state) or q.shape[2]!=32 or ctx.shape!=(len(state),32):
        raise ValueError('Beklenen B×T×32 soru ve B×32 bağlam.')
    l,r=_decode(state)
    hidden=np.einsum('btf,bfr->btr',_features(q,ctx),l)
    return np.einsum('btr,bdr->btd',hidden,r).astype('f')
