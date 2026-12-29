"""Ortam renk, şekil ve doğruyu bilir. Ağın gördüğü yalnızca giriş dizisidir."""
import sys,os,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'b3'
sys.path.insert(0,str(ROOT/'b2'/'kod'))
from sekil2 import revive,sensor
import duyu2 as d
from serbest import Free
import numpy as np
def model(i,name):
    assert name=='W'
    return Free(4910001+i)
def bank(i,test):
    # Eğitim ve değerlendirme farklı süreçlerdir.
    pkt=np.load(HERE/'paket.npy',mmap_mode='r')
    pkt=pkt[:,:,1024:] if test else pkt[:,:,:1024]
    v=d.duyu.decode_batch(pkt.reshape(-1,28),4)[:,:24].reshape(*pkt.shape[:-1],24)
    with np.load(ROOT/'b2'/'sonuc'/f'{i:02}'/'ag.npz') as z:net,norm,ext=revive(i,'B',z)
    feat=net.visual((sensor(v,False)-norm[0])/norm[1],(v-ext[0])/ext[1])[0]
    return feat,np.pad(v,[(0,0)]*3+[(0,8)])
def scene(i,mode):
    test=mode=='test'
    n={'train':61440,'test':384,'review':4096,'mix':256,'old':256}[mode]
    g=np.random.default_rng(dict(train=5010001,test=5110001,mix=5210001,old=5210001,review=5310001)[mode]+i)
    c,s,p=[g.random((n,4)).argsort(1) for _ in range(3)]
    j=g.integers(256 if test else 1024,size=(n,7))
    allow=np.delete(np.arange(4),i%4)
    k=np.tile(np.arange(4),n) if test else g.choice(allow,n)
    if mode in ('mix','old'):
        # Örnek sayıları denetimli, blok düzeni öğrenciye gitmez.
        k=np.tile(allow,64)
        k=np.column_stack([k.reshape(-1,3),g.choice(allow,64)])
        if mode=='mix':k[:,3]=i%4
        perms=g.random((64,4)).argsort(1)
        k=np.take_along_axis(k,perms,axis=1).ravel()
    ix=np.repeat(np.arange(n),4) if test else np.arange(n)
    col=np.column_stack([c[ix,0],c[ix,k//2],c[ix,2],c[ix[:,None],2+p[ix]//2]])
    sh=np.column_stack([s[ix,0],s[ix,k%2],s[ix,2],s[ix[:,None],2+p[ix]%2]])
    y=(p[ix]==k[:,None]).argmax(1)
    assert not (col[:,:2,None]==col[:,None,2:]).any()
    assert not (sh[:,:2,None]==sh[:,None,2:]).any()
    if mode not in ('test','mix'):assert not (k==i%4).any()
    return col,sh,j[ix],y,k
def fit_scale(z,arm):
    x=z[:1024].reshape(-1,32)
    avg=x.mean(0)
    scale=np.diag(1./np.maximum(.1,x.std(0)))
    if arm=='W':
        h=(x-avg)@scale
        e,u=np.linalg.eigh(h.astype('d').T@h/len(h))
        scale=(scale@(u*(np.maximum(e,0)+.05)**-.5)@u.T).astype('f')
    return avg,scale
