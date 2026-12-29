"""AVUL 0.001 · Donmuş görme yollarının yalnız kullanılan kollarını yeniden eğitir."""
from pathlib import Path
import argparse,os,sys,hashlib,json
from concurrent.futures import ProcessPoolExecutor
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/p/'kod') for p in ('b5','b4','b3','b2','revB','rev2','bilsem')]
import bir,sekil2,train_w,kos
import numpy as np

def train(i):
    folder=ROOT/'rev2/sonuc'/f'{i:02}'
    shape=ROOT/'b2/sonuc'/f'{i:02}'
    rel=ROOT/'b3/sonuc'/f'{i:02}'
    dest=ROOT/'b5/kayit'
    for d in (folder,shape,rel):d.mkdir(parents=True,exist_ok=False)
    kos.runlearn((i,folder))
    sekil2.train((i,shape))
    train_w.train((i,'W',rel))
    digest=bir.akim.train((i,dest))
    return i,digest

def run(n):
    if not __debug__:raise RuntimeError('Denetimleri açın.')
    if not 1<=n<=12:raise ValueError('1–12 başlangıç gerekli')
    bir.install()
    (ROOT/'b5/kayit').mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=int(os.getenv('JOBS','4'))) as pool:
        for i,digest in pool.map(train,range(n)):
            print(f'Görsel çekirdek {i+1}/{n} · REV5 {digest}',flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--adet',type=int,default=12)
    run(cli.parse_args().adet)
