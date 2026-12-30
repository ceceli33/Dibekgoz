from pathlib import Path
import json,hashlib,sys,os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import duyu,cizim,bakis,esalan
C=Path('cal')
S=Path('sonuc')
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def save(f,d):
    with Path(f).open('x',encoding='utf8') as fp:json.dump(d,fp,allow_nan=False,ensure_ascii=False,sort_keys=True,indent=1,default=lambda x:x.tolist())
def read(f):return json.loads(Path(f).read_text())
def evt(no,d):
    save(S/f'{no:02}.json',d)
    print(no,str(d)[:140],flush=True)
def old():
    seen=set(duyu.past())
    for j in range(6):
        prev=np.load(f'once/lab/p{j}.npy')
        extra=set(map(bytes,prev.reshape(-1,28)))
        assert not seen.intersection(extra)
        seen.update(extra)
    return seen
def sample(t):
    phase,cat,k=t
    style=100_000_000+phase*10_000_000+cat*100_000+k
    if phase in (3,6,7):return esalan.draw(cat-15,style)
    return cizim.draw('kart' if cat<16 else 'adet',cat%16,style)
def make(t):
    pkt=bakis.paketler(sample(t))
    return pkt
def pools(indices):
    seen=old()
    with ProcessPoolExecutor(int(os.getenv('JOBS','6'))) as workers:
        for j in indices:
            if j==4:
                aug=np.load(C/'b8.npy')
                more=set(map(bytes,aug[:,:,0].reshape(-1,28)))
                assert len(more)==24*96 and more.isdisjoint(seen)
                seen.update(more)
            file=C/f'b{j}.npy'
            start=16 if j in (3,6,7) else 0
            n=192 if j==0 else 48
            if file.exists():
                out=np.load(file)
            else:
                # Unique whole packets. Shared local textures are allowed.
                todo=[]
                for cat in range(start,24):
                    selected=0
                    for k in range(30000):
                        t=(j,cat,k)
                        key=bytes(duyu.rgb(sample(t)))
                        if key in seen:continue
                        seen.add(key)
                        todo.append(t);selected+=1
                        if selected==n:break
                    assert selected==n,(j,cat,selected)
                out=np.stack(list(workers.map(make,todo,chunksize=8))).reshape(24-start,n,21,28)
                np.save(file,out)
                save(C/f'b{j}.json',todo)
                for x in out[:,:,0].reshape(-1,28):seen.remove(bytes(x))
            assert out.shape==(24-start,n,21,28) and out.dtype==np.uint8 and (out[...,12:]==136).all()
            whole=set(map(bytes,out[:,:,0].reshape(-1,28)))
            assert len(whole)==(24-start)*n and not seen.intersection(whole)
            seen.update(whole)
            print(j,len(whole),sha(file)[:10],flush=True)
if __name__=='__main__':pools(range(int(sys.argv[1])))
