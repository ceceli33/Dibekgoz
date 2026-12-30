"""Sadece geliştirme tanısı. Sınıfları modelin eğitimine aktarmadan ayırt edilebilirliği ölçer."""
from pathlib import Path
import os
import numpy as np
import duyu

def unit(x):
    return (x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-7)).astype('f')

def measures(x,y):
    x,y=unit(x),unit(y)
    proto=unit(x.mean(1))
    classes=np.arange(len(x))[:,None]
    pred=(y @ proto.T).argmax(axis=2)
    hit=pred==classes
    return np.r_[hit.mean(),abs(pred-classes).mean(),hit.mean(1)]

def decode(q):
    z=q[..., :12].copy().reshape(-1,12)
    return duyu.k.t.b.a.o.d.duyu.decode_batch(z,4).reshape(*q.shape[:2],24)

def main():
    folder=Path(os.environ.get('DENEY','lab'))
    a,b=[np.load(folder/name,allow_pickle=False) for name in ('p0.npy','p1.npy')]
    assert a.shape==(24,96,28) and b.shape==(24,32,28)
    assert set(map(bytes,a.reshape(-1,28))).isdisjoint(map(bytes,b.reshape(-1,28)))
    raw=measures(decode(a)[16:],decode(b)[16:])
    reps=np.stack([measures(duyu.encode(i,a)[16:],duyu.encode(i,b)[16:]) for i in range(12)])
    for name,res in [('ham12',raw),('donuk32',reps.mean(0))]:
        print(name, 'isabet %',res[0]*100,'ortalama mutlak adet farkı',res[1],
              'adet başına isabet %',np.round(res[2:]*100,3))
    print('Görme ağı başlangıçları %',reps[:,0]*100)
if __name__=='__main__':main()
