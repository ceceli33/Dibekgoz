"""REV9. Sabit çekirdek, değişmez paketler ve ayrı deney ortamları."""
import os,sys,json,hashlib
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'b8/kod'))
import banka8 as b,kos8,deneyim8,goz8,serbest8
from uyku7 import packet_h
np=b.np
prev=b.prev
o=b.o
unit=prev.unit
sha=kos8.sha
def verify():
    if not __debug__:raise RuntimeError('Denetimleri açın.')
    kos8.verify()
def bankset():
    seen=b.history()|b.a.codes(np.load(ROOT/'b8/girdi.npz')['pkt'])
    for phase in range(8):
        path=HERE/f'b{phase}.npz'
        if path.exists():
            with np.load(path) as f:p,ids=f['pkt'],f['ids']
        else:
            packs=[];idx=[]
            start=29000000+100000*phase
            for j in range(start,start+100000):
                raw=b.a.style(j,seen)
                if raw is None or len(b.a.codes(raw))!=16:continue
                if set(map(bytes,raw.reshape(-1,28)))&set().union(*(b.a.codes(x) for x in packs)):continue
                packs.append(raw);idx.append(j)
                if len(idx)==32:break
            p=np.stack(packs,axis=2)
            ids=np.array(idx)
            with path.open('xb') as f:np.savez_compressed(f,pkt=p,ids=ids)
        b.a.validate(p,ids)
        assert not seen&b.a.codes(p)
        seen.update(b.a.codes(p))
        print(phase,ids[0],ids[-1],p.shape,flush=True)
def bank(i,phase):
    p=np.load(HERE/f'b{phase}.npz')['pkt'].reshape(-1,28)
    h=packet_h(i,p)
    h.setflags(write=False)
    return h
def frozen(i):
    return (*kos8.restore(i,ROOT/'b8/kayit'),prev.restore(i,ROOT/'b7/kayit').M)
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False,default=lambda x:x.item())+'\n')
if __name__=='__main__':verify();bankset()
