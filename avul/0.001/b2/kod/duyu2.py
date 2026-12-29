"""Bağlarca 01B REV2. Kartın yalnız RGB değerlerinden 24 adet 4 bitlik ölçü."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[var]='1'
from pathlib import Path
import sys,json,hashlib
import numpy as np
B2=Path(__file__).resolve().parents[1]
BASE=B2.parent
sys.path.insert(0,str(BASE/'revB'/'kod'))
import ortam as b
from ortam import duyu,bellek
def mask(kind,j):
    # Her dört şekil için aynı j ile aynı alan, dönme, konum, en-boy çarpanı.
    rng=np.random.default_rng(23610000+int(j))
    shift=rng.uniform(-.035,.035,2)
    a=np.deg2rad(rng.uniform(-8,8) if j<1280 else rng.choice([-1,1])*rng.uniform(13,23))
    stretch=rng.uniform(.96,1.04)
    area=int(rng.integers(1000,1313))
    iy,ix=np.indices((80,80))
    x=((ix+.5)/80-.5)*1.25-shift[0]
    y=(iy+.5)/80-.5-shift[1]
    u=(np.cos(a)*x+np.sin(a)*y)/stretch
    v=(-np.sin(a)*x+np.cos(a)*y)*stretch
    lo=np.minimum(abs(u),abs(v))
    hi=np.maximum(abs(u),abs(v))
    if kind==0:q=u*u+v*v
    elif kind==1:q=hi
    elif kind==2:q=np.maximum(2*v,np.sqrt(3)*abs(u)-v)
    elif kind==3:q=np.maximum(hi,lo/.36)
    else:raise ValueError(kind)
    m=np.zeros(6400,'u1')
    m[np.argpartition(q.ravel(),area-1)[:area]]=1
    return m.reshape(80,80)

def angles(luma):
    w=np.asarray(luma,dtype='d')
    bg=np.median(np.r_[w[0,:],w[-1,:],w[1:-1,0],w[1:-1,-1]])
    mass=np.abs(w-bg)
    y,x=np.nonzero(mass>0)
    if len(y)<2:return np.full(6,-1.,'f')
    m=mass[y,x]
    z=x*5.+1j*y*4.
    z-=np.sum(m*z)/m.sum()
    r=np.abs(z)
    unit=z/np.maximum(r,1e-12)
    weights=m*r**4
    weights/=max(weights.sum(),1e-18)
    a=unit.copy()
    out=[]
    for _ in range(6):
        out.append(abs(weights@a))
        a*=unit
    return (2*np.sqrt(out)-1).astype('f')
def convert(pic):
    # 80×80, RGB. Yatay beş, düşey dört kez tekrarlanan bir kartın blok ortalamaları.
    x=np.asarray(pic,dtype='f')
    assert x.shape==(80,80,3)
    y=x@np.array([.299,.587,.114],'f')
    lum=(x.reshape(4,20,4,20,3).mean((1,3))@np.array([.299,.587,.114],'f')).reshape(16)
    L=(lum-lum.mean())/52
    m=x.mean((0,1))
    ch=np.array([m[0]-m[1],m[2]-m[1]],'f')/48
    f=np.concatenate([L,ch,angles(y)])
    code=bellek.encode(f,4)
    assert len(code)==12
    z=x.reshape(2,40,2,40,3).mean((1,3)).reshape(-1,3)
    old=bellek.encode(np.r_[L,(z[:,0]-z[:,1])/48,(z[:,2]-z[:,1])/48],4)
    return np.frombuffer(code,'u1'),np.frombuffer(old,'u1')
def picture(c,sh,j):
    return ((1-mask(sh,j))[:,:,None]*duyu.PAL[c]).astype('u1')
