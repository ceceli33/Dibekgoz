"""Sadece ortam gizli kimliği ve soru anahtarını taşır."""
import sys,os,hashlib
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
B4=Path(__file__).resolve().parents[1]
ROOT=B4.parent
sys.path.insert(0,str(ROOT/'b3/kod'))
from alan import d,np,model,revive,sensor
sys.path.insert(0,str(ROOT/'b3/ek'))
from ayrik import fresh
MAX=9
STEPS=400
BATCH=192
STUDENTS=12
def packets(test):
    if test:
        with np.load(B4/'yeni.npz') as f:return f['pkt'].reshape(-1,28)
    return np.load(ROOT/'b3/paket.npy')[:,:,:1024].reshape(-1,28)
def board(i,r,n,test):
    c,h,p=r.random((3,n,4)).argsort(2)
    if test:
        k=np.tile(np.arange(4),n)
        row=np.repeat(np.arange(n),4)
    else:
        k=r.choice(np.delete(np.arange(4),i%4),n)
        row=np.arange(n)
    def make(a,l):return np.column_stack([a[row,0],a[row,(k>>l)&1],a[row,2],a[row[:,None],2+((p[row]>>l)&1)]])
    clean=make(c,1)*4+make(h,0)
    goal=p[row].argsort(1)[np.arange(len(row)),k]
    assert test or not (k==i%4).any()
    return clean,goal,k
def camera(r,clean,styles,test,sticky=False):
    n=len(clean)
    # Tüm seçenekler için aynı sensör koşulları, doğru şık ve kural bilinmiyor.
    dif=r.integers(3,size=n//4 if test else n)
    if test:dif=dif.repeat(4)
    bad=r.random((n,7,MAX))<np.array([0.,.25,.45])[dif,None,None]
    off=r.integers(1,16,size=bad.shape)
    if sticky:bad,off=bad[:,:,:1],off[:,:,:1]
    visible=(clean[:,:,None]+bad*off)%16
    idx=visible*styles+r.integers(styles,size=(n,7,MAX))
    return idx,dif
def prepare(i,test):
    pkt=packets(test)
    assert pkt.dtype==np.uint8 and (pkt[:,12:]==136).all()
    v=d.duyu.decode_batch(pkt,4)[:,:24]
    with np.load(ROOT/'b2/sonuc'/f'{i:02}'/'ag.npz') as f:enc,norm,ext=revive(i,'B',f)
    z=enc.visual((sensor(v,False)-norm[0])/norm[1],(v-ext[0])/ext[1])[0]
    net=model(i,'W')
    with np.load(ROOT/'b3/sonuc'/f'{i:02}'/'W.npz') as w:
        z=(z-w['avg'])@w['scale']
        pos=0
        for a in net.W:
            a[:]=w['w'][pos:pos+a.size].reshape(a.shape)
            pos+=a.size
            a.setflags(write=False)
        assert pos==len(w['w'])
    h=np.tanh(z@net.W[0]+net.W[1])
    return net,z,h
