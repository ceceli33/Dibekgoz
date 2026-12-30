"""Yalnız dış ortam. Gizli adet kimliklerini görsel paketlere dönüştürmek gerekir."""
import numpy as np


def adet(r, n):
    # Her eşleme, fark ve toplamı birlikte 1..8'i birer kez kapsayan
    # dört işlem çifti verir. Aynı soru girdisi iki kural için de geçerlidir.
    y = r.integers(1, 9, size=n, dtype=np.int64)
    # Eşit ağırlıkta iki eşleme. Her biri kendi tersidir.
    maps = np.array([[5,4,7,2,1,8,3,6], [7,4,5,2,3,8,1,6]], dtype=np.int64)
    other = maps[r.integers(2, size=n), y-1]
    a = (other+y)//2
    b = np.abs(other-y)//2
    plus = y > other
    # Örnekler de her iki işlemin tanım kümesinden seçilir.
    i, j = np.tril_indices(8,-1)
    ok = i+j+2 <= 8
    pairs = np.stack([i[ok]+1,j[ok]+1],axis=1)
    rank = r.random((n,len(pairs)))
    same = (pairs[None,:,0]==a[:,None]) & (pairs[None,:,1]==b[:,None])
    rank[same] = 2.
    train = pairs[rank.argsort(1)[:,:3]]
    u,v = train[:,:,0],train[:,:,1]
    z = np.where(plus[:,None], u+v, u-v)
    query = np.stack([a,b],axis=1)
    all_pairs = np.concatenate([train,query[:,None]],axis=1)
    flip = r.integers(2,size=(n,4,1)).astype(bool)
    all_pairs = np.where(flip,all_pairs[:,:,::-1],all_pairs)
    ctx = np.full((n,12),-1,dtype=np.int64)
    ctx[:,1:10] = np.concatenate([all_pairs[:,:3],z[:,:,None]],axis=2).reshape(n,9)+15
    ctx[:,10:] = all_pairs[:,3]+15
    return ctx,y+15
