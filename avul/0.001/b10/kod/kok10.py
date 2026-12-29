"""Önceki arşiv, ortak duyum, farklı çizimler ve model kimliği."""
import sys, os, hashlib, json
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='1'
sys.dont_write_bytecode=True
if not __debug__:raise RuntimeError('Denetimleri devre dışı bırakmayın.')
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'b9/kod'))
import temel9 as t, olc9 as o, egit9 as e, karar9 as k9, avul9c as oldA, guven9b as oldG, ortak9b as oldM, serbest9 as oldF
np=t.np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(path,x):
    with Path(path).open('x') as f:json.dump(x,f,allow_nan=False,ensure_ascii=False,sort_keys=True,indent=1,default=lambda x:x.item());f.write('\n')
def read(p):return json.loads(Path(p).read_text())
def check(d):
    for s in Path(d).read_text().splitlines():
        digest,f=s.split('  ',1)
        assert digest==sha(ROOT/f),f
def verify():
    t.verify()
    check(ROOT/'b9/DOSYALAR.sha256')
    if (HERE/'KILIT.sha256').exists():check(HERE/'KILIT.sha256')
def priors(src):
    assert [sha(Path(src)/f'{i:02}.npz') for i in range(12)]==read(Path(src)/'yerel.json')
def bank(p):
    f=np.load(HERE/f'g{p}.npz',allow_pickle=False)
    z=f['pkt']
    t.b.a.validate(z,f['ids'])
    return z
def build(n):
    old=t.b.history()|t.b.a.codes(np.load(ROOT/'b8/girdi.npz')['pkt'])
    for i in range(8):old.update(t.b.a.codes(np.load(ROOT/f'b9/b{i}.npz')['pkt']))
    for p in range(n):
        path=HERE/f'g{p}.npz'
        seen=old.copy()
        if not path.exists():
            blocks=[];ids=[]
            start=42000000+p*500000
            for j in range(start,start+500000):
                a=t.b.a.style(j,seen)
                if a is None:continue
                items=t.b.a.codes(a)
                if len(items)!=16:continue
                seen.update(items);blocks.append(a);ids.append(j)
                if len(ids)==32:break
            raw=np.stack(blocks,axis=2)
            t.b.a.validate(raw,np.array(ids))
            with path.open('xb') as out:np.savez_compressed(out,pkt=raw,ids=np.array(ids))
        items=t.b.a.codes(bank(p))
        assert not items&old and len(items)==512
        old.update(items)
        print('Yeni 28 baytlık duyumlar',p,len(items),sha(path),flush=True)
def field(i,p):
    h=t.packet_h(i,bank(p).reshape(-1,28))
    assert np.isfinite(h).all() and h.shape==(512,32)
    h.setflags(write=False)
    return h
if __name__=='__main__':
    verify()
    build(int(sys.argv[1]))
    if len(sys.argv)>2:priors(sys.argv[2])
