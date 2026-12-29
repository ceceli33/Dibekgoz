"""REV9. Tek ardışık ağırlık matrisi. Kullanılan bilgi yalnızca açık ipucu,
görsel bağlam ve seçilmiş duyumlar. Yükleme için başka yerden veri okumaz.
"""
import numpy as np

_H = 512
_COLUMNS = 32
_PACK = _H * _COLUMNS + 4
_RIDGE = .5

def init(batch):
    """Her akış için sıfır tahminle başlayan, sıfır durum."""
    return np.zeros((batch, _PACK), dtype='u1')

def _encode(w):
    if not np.isfinite(w).all():
        raise ValueError('Sonlu olmayan ağırlık')
    scale = (np.max(np.abs(w),axis=(1,2))/127.).astype('<f4')
    quant = np.rint(w/np.maximum(scale[:,None,None],1.e-30))
    out = init(len(w))
    out[:,:-4] = np.clip(quant,-127,127).astype('i1').view('u1').reshape(len(w),-1)
    out[:,-4:] = scale.view('u1').reshape(len(w),4)
    return out

def _decode(state):
    if state.dtype != np.uint8 or state.ndim!=2 or state.shape[1]!=_PACK:
        raise ValueError('Ağırlık durumu beklenen biçimde değil.')
    scales = np.ascontiguousarray(state[:,-4:]).view('<f4').reshape(-1,1,1)
    if not np.isfinite(scales).all() or (scales<0).any():
        raise ValueError('Ölçek geçersiz.')
    return state[:,:-4].view('i1').reshape(-1,_H,_COLUMNS).astype('d')*scales

def _unit(x):
    x=np.asarray(x,dtype='d')
    if not np.isfinite(x).all():raise ValueError('Sonlu olmayan etkinlik')
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)

def _features(x,ctx):
    # Ortak merkezcil (Gauss) benzerlik çekirdeğinin sinüs ve kosinüs bileşenleri.
    p=np.random.default_rng(2525000).normal(size=(64,_H//2))
    z=np.einsum('btd,df->btf',_unit(x),1.4*p[:32])
    z+=np.einsum('bd,df->bf',_unit(ctx),2.3*p[32:])[:,None,:]
    return np.concatenate([np.cos(z),np.sin(z)],axis=2)/np.sqrt(_H//2)

def write(state,k,v,ctx,mask):
    """Önceki matrise göre şu anda gözlenen artık hatayı öğren."""
    k,v,ctx,mask=map(np.asarray,(k,v,ctx,mask))
    if (k.shape!=(len(state),12,32) or v.shape!=k.shape
        or ctx.shape!=(len(state),32) or mask.shape!=k.shape[:2]
        or not np.isin(mask,(False,True)).all()):
        raise ValueError('Beklenen 12 gözlem, bir bağlam ve bir seçim maskesi.')
    w=_decode(state)
    open_=mask[...,None].astype(bool)
    x=_features(np.where(open_,k,0.),ctx)*open_
    y=_unit(np.where(open_,v,0.))
    # Geçici 12 × 12 çözüm. Kapalı satırlar artığı etkilemez.
    xt=x.transpose(0,2,1)
    delta=xt@np.linalg.solve(x@xt + _RIDGE*np.eye(12),y-x@w)
    result=_encode(w+delta)
    return np.where(open_.any(1),result,state)

def read(state,q,ctx):
    """Sorgular kendi aralarında ve diğer akışlarla bilgi paylaşmaz."""
    q,ctx=map(np.asarray,(q,ctx))
    if q.ndim!=3 or len(q)!=len(state) or q.shape[2]!=32 or ctx.shape!=(len(state),32):
        raise ValueError('Beklenen B×T×32 soru ve B×32 bağlam.')
    return np.einsum('btf,bfd->btd',_features(q,ctx),_decode(state)).astype('f')
