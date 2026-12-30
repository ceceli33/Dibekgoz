"""Her ağın sabit başlangıcını tohum ve duyusal eşlerden üret."""
import os,sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
sys.dont_write_bytecode=True
import numpy as np
from model_source import build_one

GROUPS='VUTNEFK'
JOBS=[f'{g}{i:02d}' for g in GROUPS for i in range(12)]

def make(job):
    source,dest,name=job
    z0=np.load(source,allow_pickle=False)
    blocks,active,links=build_one(name,z0)
    for j,block in blocks.items():
        np.savez(dest/f'{name}_{j}.npz',**block)
    (dest/f'{name}.json').write_text(json.dumps(dict(active=active,links=links),sort_keys=True))
    return name

def train(source,dest,workers,jobs=JOBS):
    dest.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(workers) as ex:
        tasks=[(source,dest,name) for name in jobs]
        for i,name in enumerate(ex.map(make,tasks),1):
            print('Başlangıç',i,'/',len(jobs),name,flush=True)

if __name__=='__main__':
    train(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
