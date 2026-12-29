"""01B REV5. Salt okunur deney, öğrenme bir süreç, sınav başka süreç."""
from banka import HERE,ROOT,o,np,codes,prior
from ogrenci5 import Student,unit,sq,answer,slot_features,D,EXTRA
import os,sys,json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
STEPS=400
BATCH=128
N=384
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    if not __debug__:raise RuntimeError('Denetimleri açın')
    for line in (HERE/'DOSYALAR.sha256').read_text().splitlines():
        h,p=line.split('  ',1)
        assert sha(ROOT/p)==h,p
    with np.load(HERE/'girdi.npz') as q:
        assert not codes(q['pkt'])&set.union(*prior().values())
def train(job):
    i,dst=job
    r=np.random.default_rng(15501000+i)
    cnt=np.random.default_rng(15502000+i)
    net,z,h=o.prepare(i,False)
    u=unit(h)
    v=o.d.duyu.decode_batch(o.packets(False),4)[:,:24].astype('f')
    mu=v.mean(0)
    x=v-mu
    s=Student(i)
    log=[]
    fb=np.zeros(2)
    for step in range(STEPS):
        env=o.board(i,r,BATCH,False)[0]
        idx=o.camera(r,env,1024,False)[0]
        # Keşif düzeni aynı panodaki gizli etiketlerden bağımsız.
        mode=cnt.integers(3,size=(BATCH,1))
        n=np.where(mode==0,1,np.where(mode==1,np.minimum(D,cnt.geometric(.48,size=env.shape)),cnt.integers(1,D+1,size=env.shape)))
        inp,nxt=x[idx[:,:,0]],x[idx[:,:,1]]
        fb+=[(inp*nxt).sum(dtype="d"),(inp*inp).sum(dtype="d")]
        log.append(s.update(u[idx],x[idx],n))
    hist=np.asarray(log)
    fixed=fb[0]/fb[1]
    a={str(j):w for j,w in enumerate(s.params())}
    path=dst/f'{i:02}.npz'
    np.savez_compressed(path,mu=mu,fixed=fixed,trace=hist[:,2:].reshape(20,20,3).mean(1),**a)
    return sha(path)
def restore(i,dst):
    s=Student(i)
    with np.load(dst/f'{i:02}.npz') as a:
        for k,w in enumerate(s.params()):
            w[:]=a[str(k)]
            w.setflags(write=False)
        return s,a['mu'],float(a['fixed'])
def path(s,u,idx):
    # Ortam yalnızca istenen adresin o andaki etkinliğini aktarır.
    n=np.ones(idx.shape[:2],'i')
    sums=u[idx[:,:,0]].copy()
    rows=np.arange(len(n))
    steps=[]
    for t in range(EXTRA):
        if not len(rows):break
        j,go,y=s.ask(sums[rows]/n[rows,:,None].astype('f'),n[rows])
        if t==0:initial=y.copy()
        steps.append((rows.copy(),j.copy(),go.copy()))
        rows,j=rows[go],j[go]
        sums[rows,j]+=u[idx[rows,j,n[rows,j]]]
        n[rows,j]+=1
    return n,steps,initial
def batch(s,net,h,u,idx,n,controls=False):
    # arrays passed to the learner contain zero at every unopened position
    t=int(n.max())
    seen=np.arange(t)<n[...,None]
    m=np.zeros((*seen.shape,32),'f')
    um=np.zeros_like(m)
    opened=idx[:,:,:t][seen]
    m[seen]=h[opened]
    um[seen]=u[opened]
    w=s.mix(um,n)
    assert np.isfinite(w).all() and np.allclose(w.sum(2),1,atol=2.e-6) and (w[~seen]==0).all()
    pred=answer(net,m,w)
    if not controls:return pred
    avg=answer(net,m,seen/n[...,None].astype('f'))
    top=answer(net,m,np.eye(t,dtype='f')[w.argmax(2)])
    raw=s.mem.out(slot_features(um,um.sum(2)/n[...,None].astype('f'),n))[...,0]
    e=np.exp(np.where(seen,raw,-np.inf))
    soft=answer(net,m,e/e.sum(-1,keepdims=True))
    pad=np.pad(w,((0,0),(0,0),(0,D-t)))
    zero=m.copy()
    zero[w==0]=0
    assert np.array_equal(pred,answer(net,zero,w))
    return pred,pad,avg,top,soft
