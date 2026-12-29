"""Sürüm 0.001'in tam çalışmasının çıktısını yalnız okur."""
import os,sys,hashlib,json
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
if not __debug__:raise RuntimeError('Denetimleri açık bırakın.')
sys.dont_write_bytecode=True
KIT=Path(__file__).resolve().parent
ROOT=Path(os.environ['AVUL001']).resolve()
OUT=Path(os.environ['AVUL002']).resolve()
assert not OUT.is_relative_to(ROOT) and not ROOT.is_relative_to(OUT)
sys.path.insert(0,str(ROOT/'b10/kod'))
import kok10 as k,egit10,akis10
import numpy as np
from importlib import import_module
from concurrent.futures import ProcessPoolExecutor
JOBS=int(os.getenv('JOBS',4))
def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def digest(data):
    return hashlib.sha256(np.ascontiguousarray(data).tobytes()).hexdigest()
def write(path,data):
    path=OUT/path
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=1,allow_nan=False,sort_keys=True)
def read(path):
    return json.loads((OUT/path).read_text())
def kontrol():
    k.verify()
    k.check(ROOT/'MANIFEST.sha256')
    verdict=json.loads((ROOT/'yerel/karar.json').read_text())
    assert verdict['iki_sinav_gecti'] and verdict['referansla_birebir']
    for j in (3,4):
        s=ROOT/'yerel/sinav'
        for tag in ('','_karar','_imza','_ek'):
            name=str(j)+tag+'.json'
            assert sha(s/name)==sha(ROOT/'b10/son'/name)
        assert all(json.loads((s/f'{j}_karar.json').read_text())['ana']['gates'])
def load(i,name):
    if name=='eski':
        p=ROOT/'yerel/model/akis10'/f'{i:02}.npz'
        assert sha(p)==json.loads((ROOT/'b10/agirliklar.json').read_text())['akis10'][i]
        return egit10.weights(ROOT/'yerel/model','akis10',i)
    if name in ('son','cogunluk','hareketli'):return []
    with np.load(OUT/'agirlik'/name/f'{i:02}.npz',allow_pickle=False) as f:return [f[q] for q in f.files]
def frozen(i,bank):
    assert bank.dtype==np.uint8 and bank.shape==(4,4,32,28) and (bank[...,12:]==136).all()
    return k.t.packet_h(i,bank.reshape(-1,28)).astype('f')
def fit(job):
    i,name=job
    path=OUT/'agirlik'/name/f'{i:02}.npz'
    path.parent.mkdir(exist_ok=True,parents=True)
    raw=k.t.o.packets(False)
    assert raw.dtype==np.uint8 and raw.shape==(16384,28)
    h=k.t.packet_h(i,raw).astype('f')
    x=akis10.world(np.random.default_rng(8020000+i),h,4096,True)
    x.setflags(write=False)
    p=import_module(name).fit(x,8030000+i)
    assert all(np.isfinite(v).all() for v in p)
    with path.open('xb') as f:np.savez_compressed(f,*p)
    return [name,i,sha(path),sum(v.nbytes for v in p),digest(x)]
def train(names,first,count):
    kontrol()
    with ProcessPoolExecutor(JOBS) as pool:
        for r in pool.map(fit,[(i,name) for name in names for i in range(first,count)]):
            print(*r[:4],flush=True)
            write(f'egitim/{r[0]}/{r[1]:02}.json',r)
if __name__=='__main__':train(sys.argv[3:],int(sys.argv[1]),int(sys.argv[2]))
