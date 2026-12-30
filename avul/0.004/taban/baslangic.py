"""İlk 0.004 modelinin seçilen 37. adayını kaynak kodundan yeniden eğit."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import json
import temsil,ortam,ileri

def egit(i):
    p=temsil.fit(11,440200+i)
    x,y=ortam.training(temsil.code(11,p,0),440300+i)
    q=ileri.fit(x.reshape(len(x),-1),y,440400+i,1200)
    np.savez('kilit/p%02d.npz'%i,**p)
    np.savez('kilit/q%02d.npz'%i,**q)
    return i

def say(i,k):
    with np.load('kilit/p%02d.npz'%i) as p: v,b=[temsil.code(11,dict(p),s) for s in (k,k+1)]
    with np.load('kilit/q%02d.npz'%i) as saved:q=dict(saved)
    seed=615000+k*1000+i*20
    out=[]
    for m in (0,1):
        x,c,t=ortam.match(b,m,seed+m)
        out.append(ortam.score(x,c,t))
    for j in range(3,11):
        x,c,t,_=ortam.test(v,j,seed+j)
        out.append(ortam.score(ileri.predict(q,x.reshape(len(x),-1)),c,t))
    z=np.stack(out)
    return (z[...,0]==z[...,1]).sum(1)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='egit':
        temsil.etkinlik(11,0)
        with ProcessPoolExecutor(3) as pool:
            for i in pool.map(egit,range(12)):
                print('0.004 taban öğrenci',i+1,'/ 12',flush=True)
    elif sys.argv[1]=='olc':
        scores={}
        for k,t in [(3,'A'),(5,'B')]:
            counts=np.stack([say(i,k) for i in range(12)])
            scores[t]=counts.tolist()
            print('0.004 ilk soruları',t,'ortalama',round(100*counts.mean()/256,4))
        Path('taban.json').write_text(json.dumps(scores))
    else:raise ValueError('egit veya olc bekleniyor')
