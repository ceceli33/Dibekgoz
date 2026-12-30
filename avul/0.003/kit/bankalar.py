import duyu, cizim, numpy as np, hashlib
from pathlib import Path
import sys
def bankalar(n):
    old=set(duyu.past())
    for phase in range(n):
        xs=[]
        for cat in range(24):
            is_count=cat>=16
            pool=[]
            for style in range(81_000_000+phase*100000+cat*3000,81_000_000+phase*100000+(cat+1)*3000):
                img=cizim.draw('adet' if is_count else 'kart',cat%16,style)
                item=duyu.rgb(img)
                if bytes(item) in old:continue
                old.add(bytes(item));pool.append(item)
                if len(pool)==(96 if phase==0 else 32):break
            assert len(pool)==(96 if phase==0 else 32)
            xs.append(pool)
        out=np.array(xs)
        assert out.shape==(24,len(pool),28) and out.dtype==np.uint8 and (out[:,:,12:]==136).all()
        path=Path(f'lab/p{phase}.npy')
        if path.exists():assert np.array_equal(out,np.load(path))
        else:np.save(path,out,allow_pickle=False)
        print(phase,out.shape,hashlib.sha256(out.tobytes()).hexdigest(),flush=True)
if __name__=='__main__':bankalar(int(sys.argv[1]))
