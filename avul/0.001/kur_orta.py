"""AVUL 0.001 · Gözlem bankasından REV7 ve REV8 bileşenlerini yeniden eğit."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import os
import sys

for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS'):
    os.environ[name]='1'
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'b8/kod'))
import kos8
from kos8 import np,prev

def train(i):
    f7=ROOT/'b7/kayit'
    f8=ROOT/'b8/kayit'
    # REV7'de başka ağlardan bağımsız eğitilen M seçicisinin dokuz dizisi yeterlidir.
    m=prev.train(i,f7)
    check=prev.restore(i,f7).M
    for left,right in zip(m.parameters(),check.parameters(),strict=True):
        assert np.array_equal(left,right)
    kos8.train(i,f8)
    kos8.restore(i,f8)
    return i,[kos8.sha(d/f'{i:02}.npz') for d in (f7,f8)]

def run(n=12,strict=False):
    if not 1<=n<=12:
        raise ValueError('Başlangıç sayısı 1–12 arasında olmalı.')
    kos8.verify()
    for i in range(n):
        for name in [f'rev2/sonuc/{i:02}/ag.npz',f'b2/sonuc/{i:02}/ag.npz', f'b3/sonuc/{i:02}/W.npz',
                     f'b5/kayit/{i:02}.npz']:
            if not (ROOT/name).is_file():
                raise FileNotFoundError(f'{name} eksik. Önce kur_alt.py ile eğitin.')
    expected={}
    for line in (ROOT/'b8/beklenen.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        expected[path]=digest
    for directory in ('b7/kayit','b8/kayit'):
        (ROOT/directory).mkdir(exist_ok=False)
    workers=min(n,max(1,int(os.getenv('JOBS','3'))))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,digests in pool.map(train,range(n)):
            for stage,digest in zip((7,8),digests,strict=True):
                path=f'b{stage}/kayit/{i:02}.npz'
                if digest!=expected[path]:
                    msg=f'{path} dosyası referansla bayt düzeyinde farklı.'
                    if strict:
                        raise ValueError(msg)
                    print(msg,flush=True)
            print(f'REV7 bellek ve REV8 bileşenleri okundu. {i+1}/{n}',flush=True)
    kos8.verify()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adet',type=int,default=12)
    parser.add_argument('--strict',action='store_true',
                        help='Yerel ağırlık dosyalarının özeti farklıysa dur.')
    args=parser.parse_args()
    run(args.adet,args.strict)
