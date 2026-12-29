"""Görev üretimi ve Bağlarca'ya giriş. Öğrenciye hedef, sıra, sınıf iletilmez."""
from pathlib import Path
import sys,json,itertools,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1]
OLD=R.parent/'rev2'
sys.path[:0]=[str(OLD/'kod'),str(R.parent/'bilsem'/'kod')]
import duyu,bellek
from ogrenci import unpack,scale,Student
from ortam2 import prepare
from kos import board
PAIRS=np.array(list(itertools.combinations(range(4),2)))
def meta(i):
    m=json.loads((OLD/'sonuc'/f'{i:02}'/'bolum.json').read_text())
    # Her saklı renk çifti, altı farklı şekil çiftiyle eşlenir.
    shapes=np.array(json.loads((R/"esleme.json").read_text())[i])
    m.update(shape=shapes.tolist(),seedB=420001+i)
    return m
def scene(i,kind):
    # Ham sınıf yalnız ortam içinde, çizimden önce kartlar ve sesler hazırlanır.
    m=meta(i)
    c,d=np.array(m['color']),np.array(m['digit'])
    four=kind=='dort'
    train=kind=='egit'
    familiar=kind=='tanidik'
    n=46080 if train else 320
    rng=np.random.default_rng(m['seedB']+(0 if train else 1000 if familiar else 2000))
    if train or familiar:
        mode=rng.integers(0,2,n)
        pairs=PAIRS[rng.integers(0,6,n)]
        ca=np.where(mode[:,None]==0,c[0],pairs)
        da=np.where(mode[:,None]==0,pairs,d[0])
    else:
        ca=np.tile(c[1],(n,1))
        da=np.tile(d[1],(n,1))
    cc=ca[:,[0,0,1,1]]
    dd=da[:,[0,1,0,1]]
    if four:
        cc=np.tile(rng.permutation(n)[:,None]%4,(1,4))
        dd=np.tile(np.arange(4),(n,1))
    order=rng.random((n,4)).argsort(1)
    row=np.arange(n)[:,None]
    col,snd=cc[row,order],dd[row,order]
    sh=np.array(m['shape'])[snd]
    if train or familiar:
        style=rng.integers(0,1024,(n,4))
    else:
        style=rng.integers(0,256,(n,4))+(1280 if kind=='donuk' else 1024)
    held=np.array(m['speakers'])
    seen=np.setdiff1d(np.arange(6),held)
    if train or familiar:
        sp=seen[rng.integers(4,size=n)]
        idx=rng.integers(20,45,n)
    else:
        k=rng.permutation(n)%40
        sp=seen[k//10] if kind=='yeni' else held[k//10%2]
        idx=10+k%10
    chosen=rng.integers(4,size=n) if train else np.tile(np.arange(4),n)
    j=np.arange(n) if train else np.repeat(np.arange(n),4)
    istek=dd[j,chosen]
    token=np.array(m['sym'])[cc[j,chosen]]
    goal=(order[j]==chosen[:,None]).argmax(1)
    hidden=np.isin(col,c[1])&np.isin(snd,d[1])
    if train or familiar:assert not hidden.any()
    elif not four:assert hidden.all()
    if not train:assert (np.sort(goal.reshape(-1,4),1)==np.arange(4)).all()
    assert (np.array(m['shape'])[istek]==sh[j,goal]).all()
    return dict(c=col[j],sh=sh[j],style=style[j],sp=sp[j],idx=idx[j],istek=istek,word=token,goal=goal)
def oldset(i):
    # 01A'nın eski eğitim kaydından yalnız eğitim panoları.
    tr,_,_=prepare(i,train_only=True)
    j=np.random.default_rng(120001+i).choice(np.arange(38400,76800),15360,replace=False)
    return {k:v[j] for k,v in tr.items()}
def stimuli(z,g,a):
    # Hedefe bakmadan önceden üretilmiş ses isteği ve kart görüntülerini paketle.
    v=g[z['c'],z['sh'],z['style']]
    audio=a[z['sp'],z['istek'],z['idx']-10]
    x=np.concatenate((v,np.broadcast_to(audio[:,None,:],(len(v),4,16))),axis=-1)
    assert x.shape==(len(v),4,28) and x.dtype==np.uint8
    return x,z['word'].astype('u1')
def unpackall(x,t):
    return tuple(np.concatenate(y) for y in zip(*(unpack(x[j:j+4096],t[j:j+4096],4) for j in range(0,len(t),4096))))
def old(i,arm):
    a='L400' if arm=='L' else 'B400'
    s=Student(0,a=='L400')
    with np.load(OLD/'sonuc'/f'{i:02}'/'ag.npz') as f:
        for j,w in enumerate(s.W):w[:]=f[a+'_end'+str(j)]
        norms=[f[a+'_scale'+str(j)] for j in range(4)]
    return s,norms
