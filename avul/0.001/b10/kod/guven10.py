"""REV10. Açık kayıtların ilişkisel yapısı ve kaynakların kapsamı.
Aynı dört geri çağrım, öğrenilen yeni karışım. Her dış sorgu bağımsızdır.
"""
import numpy as np
import guven9 as a
import guven9b as b
import serbest9 as geometry

METHODS=b.METHODS

def _norm(w):
    mass=np.maximum(w.sum(-1),1e-8)
    return w/np.sqrt(mass[:,:,None]*mass[:,None,:])

def _features(net,k,v,q,old,S):
    f,s,y,raw=a._observe(k,v,q,old,S)
    base,arms=b._views(k,v,f,s,y,raw,net)
    x,r=map(a._unit,(k,q))
    # Yakınlık ölçeği için sadece içerideki on iki açık çift kullanılır.
    x=x.astype('d');y=y.astype('d');r=r.astype('d')
    dx,dy=geometry._dist(x,x),geometry._dist(y,y)
    sx,sy=geometry._scale(dx),geometry._scale(dy)
    xx=geometry._affinity(dx,sx)
    yy=geometry._affinity(dy,sy)
    qx=geometry._affinity(geometry._dist(r,x),sx)
    global_f=[]
    for g in (xx,yy,xx*yy,(xx+yy)*.5):
        # Sırasız spektrum ve yoğunluk, kesim veya küme sayısı yok.
        eigen=np.linalg.eigvalsh(_norm(g))
        global_f.extend([eigen,np.sort(g.sum(2),axis=1)])
    # Benzerliklerin karşılıklı desteği ve gözlem çakışması.
    row_mass=xx.sum(2)
    col_mass=yy.sum(2)
    joint=(xx*yy).sum(2)
    def pool(z):return np.stack([z.mean(1),z.max(1),z.min(1),z.std(1)],axis=1)
    per_query=[]
    for mask in (f[:,0,:,10],f[:,0,:,11]):
        # Eski ve serbest bellek seçicilerinin o bölümde koruduğu izler.
        for g in (xx,yy,xx*yy):
            near=(g*mask[:,None,:]).max(-1)
            global_f.append(pool(near))
        for x0 in (joint/row_mass,joint/col_mass):
            global_f.append(pool(x0*mask))
        coverage=qx*mask[:,None,:]
        per_query.append(np.stack([coverage.max(-1),coverage.sum(-1)],axis=-1))
    # Her öneri, hafızadaki karşılıklarla ayrı ayrı karşılaştırılır.
    dist=geometry._dist(arms.astype('d').reshape(len(k),-1,32),y)
    hit=geometry._affinity(dist,sy).reshape(len(k),q.shape[1],len(METHODS),-1)
    same=qx[:,:,None,:]
    other=(1.-same)
    couple=hit*same
    row_support=joint/row_mass
    col_support=joint/col_mass
    for w in (hit,couple,hit*other,couple*row_support[:,None,None,:],
              couple*col_support[:,None,None,:],hit*other*row_support[:,None,None,:]):
        per_query.extend([w.sum(-1),w.max(-1)])
    fixed=np.concatenate(global_f,axis=1)
    expanded=np.broadcast_to(fixed[:,None],(*q.shape[:2],len(fixed[0])))
    values=np.concatenate([base,expanded,*per_query],axis=-1)
    return values.astype('f'),arms

def train(i,h,old,S,seed,prior):
    # Önceki içerik kaynaklarını güncellemeden sakla. Eski güven ağı kullanılmaz.
    net=[np.array(p,copy=True) for p in prior[:8]]
    r=np.random.default_rng(seed)
    xs=[];ys=[];zs=[]
    for n in range(1,7):
        for d in (0,1):
            k,v,q,z=b._future(r,h,n,d,1536)
            x,y=_features(net,k,v,q,old,S)
            xs.append(x.reshape(-1,x.shape[-1]))
            ys.append(y.reshape(-1,len(METHODS),32))
            zs.append(a._unit(z).reshape(-1,32))
    gate=b._gate(r,np.concatenate(xs),np.concatenate(ys),np.concatenate(zs))
    return net+gate

def infer(params,k,v,q,old,S):
    x,y=_features(params[:8],k,v,q,old,S)
    weights=a._soft(a._mlp(params[8:],x.reshape(-1,x.shape[-1])).reshape(*q.shape[:2],len(METHODS)))
    return (weights[...,None]*y).sum(2),weights,y
