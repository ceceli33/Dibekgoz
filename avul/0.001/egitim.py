"""REV9 ve REV10. Yalnız dondurulmuş sürümü oluşturan önceki öğreniciler kurulur."""
from pathlib import Path
import os,sys
from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'b10/kod'))
from kok10 import t,e,oldA,oldG,np,dump,read,sha,verify
from olc9 import iliski9
from egit10 import fit
TAGS=('avul10','guven10','akis10','avul10b','guven10b')
src=ROOT/'yerel/once'
models=ROOT/'yerel/model'
def train(i):
    # Daha önce REV9'un seçtiği 3 bileşenin tohum ve öğretim sıraları.
    h=t.o.prepare(i,False)[2]
    h.setflags(write=False)
    A,_,S,old=t.frozen(i)
    parts=[oldA.train(i,h,A,31010000+i),oldG.train(i,h,old,S,31020000+i),
           iliski9.train(h,31030000+i)]
    p={k+str(j):w for k,arr in zip('abc',parts) for j,w in enumerate(arr)}
    assert all(np.isfinite(a).all() for a in p.values())
    path=src/f'{i:02}.npz'
    with path.open('xb') as f:np.savez_compressed(f,**p)
    return sha(path)
def main():
    verify()
    src.mkdir(exist_ok=False)
    for tag in TAGS:(models/tag).mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('JOBS',4))) as pool:
        previous=[]
        for j,h in enumerate(pool.map(train,range(12))):
            previous.append(h);print('REV9',j+1,'/ 12',flush=True)
        dump(src/'yerel.json',previous)
        fresh={}
        for tag in TAGS:
            fresh[tag]=[]
            for i,digest,size in pool.map(fit,[(i,src,models/tag,tag) for i in range(12)]):
                fresh[tag].append(digest)
                print(tag,i+1,'/ 12',size,'bayt',flush=True)
        dump(models/'yerel.json',fresh)
    print('REV9 ve REV10 eğitim dosyaları referansla aynı mı?',
          previous==read(ROOT/'b9/tur/12_egit.json') and fresh==read(ROOT/'b10/agirliklar.json'),flush=True)
if __name__=='__main__':main()
