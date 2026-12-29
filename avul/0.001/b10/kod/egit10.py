from kok10 import *
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
def fit(job):
    i,src,dst,tag=job
    module=import_module(tag)
    h=t.o.prepare(i,False)[2];h.setflags(write=False)
    a,_,s,g=t.frozen(i)
    pa,pg,_=e.load(i,src)
    if tag.startswith('avul'):p=module.train(i,h,a,55000000+i,pa)
    elif tag.startswith('guven'):p=module.train(i,h,g,s,55020000+i,pg)
    elif tag.startswith('akis'):p=module.train(i,h,55040000+i)
    else:raise ValueError(tag)
    assert all(np.isfinite(u).all() for u in p)
    path=dst/f'{i:02}.npz'
    with path.open('xb') as f:np.savez_compressed(f,*p)
    return i,sha(path),sum(x.nbytes for x in p)
def weights(dir,tag,i):
    with np.load(Path(dir)/tag/f'{i:02}.npz') as f:return [f[k] for k in f.files]
def train(src,dir,tag,start=0,stop=12):
    src=Path(src);dst=Path(dir)/tag
    verify();priors(src)
    dst.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('JOBS',4))) as pool:
        for info in pool.map(fit,[(i,src,dst,tag) for i in range(int(start),int(stop))]):print(tag,info,flush=True)
    priors(src)
if __name__=='__main__':train(*sys.argv[1:])
