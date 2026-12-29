"""01A REV2. Eğitim ve donmuş sınamayı ayrı işlemlerde yürütür."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[name]='1'
from pathlib import Path
import json,sys,hashlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'bilsem'/'kod'))
from ogrenci import Student,scale,stats,unpack,part
from ortam2 import prepare
ARMS=['B400']
CASES=['bilinen','saf','yeni','ses','yazi','ikisi','ikinci','degis','rakam']
def variant(arm):
    return (arm[0] if arm[0] in 'ABC' else 'B', 'idx80' if arm.endswith('80') else 'idx')

def board(z,g,a,key):
    # Kart ve istekler. Öğrenci bütün konumlarda aynı sesi görür.
    q=a[z['sp'],z['istek_d'],z[key]-10]
    images=g[z['c'],z['im']]
    packet=np.concatenate([images,np.broadcast_to(q[:,None,:],(len(q),4,16))],2)
    assert packet.shape==(len(q),4,28) and packet.dtype==np.uint8
    token=z['word'].astype('u1').copy()
    chunks=[unpack(packet[j:j+4096],token[j:j+4096],4) for j in range(0,len(q),4096)]
    return tuple(np.concatenate(s) for s in zip(*chunks))

def data(phase):
    g=np.load(ROOT/'veri'/'goz.npy',allow_pickle=False)
    with np.load(ROOT/'veri'/('egit.npz' if phase=='egit' else 'ses.npz'),allow_pickle=False) as f:
        a={k:f[k] for k in 'B'}
    if phase=='egit':
        for x in a.values():assert not x[:,:,:10].any() and not x[:,:,35:].any()
    return g,a

def runlearn(task):
    i,folder=task
    tr,_,meta=prepare(i,train_only=True)
    seed=310001+i
    assert meta['seed']==seed and len(tr['goal'])==76800
    assert not np.isin(tr['sp'],meta['speakers']).any()
    g,all_a=data('egit')
    r=np.arange(76800)
    assert all(tr[k].min()==20 and tr[k].max()==last for k,last in [('idx80',24),('idx',44)])
    for key,size in [('idx80',80),('idx',400)]:
        assert len(np.unique(np.column_stack((tr['sp'],tr['istek_d'],tr[key])),axis=0))==size
    noise=np.random.default_rng(seed+10000).random(len(r))
    sham=np.random.default_rng(seed+30000).random(len(r))<.25
    last=None
    record={}
    for arm in ARMS:
        name,key=variant(arm)
        if last!=(name,key):
            raw=board(tr,g,all_a[name],key)
            scales=stats(raw)
            obs=scale(raw,scales)
            del raw
            last=name,key
        for k,u in enumerate(scales):record[arm+'_scale'+str(k)]=u.copy()
        s=Student(seed+20000,arm=='L400')
        assert sum(x.size for x in s.W)==(864 if arm=='L400' else 7936)
        action=np.empty(len(r),'u1')
        bit=np.empty(len(r),bool)
        for j in range(1200):
            sl=slice(j*64,j*64+64)
            panel=part(obs,sl)
            a=s.choose(panel,noise[sl])
            reward=sham[sl] if arm=='R400' else (a==tr['goal'][sl])
            s.update(panel,a,reward)
            action[sl]=a
            bit[sl]=reward
            if j in (599,1199):
                tag=arm+('_mid' if j==599 else '_end')
                for k,u in enumerate(s.W):
                    assert np.isfinite(u).all()
                    record[tag+str(k)]=u.copy()
        assert s.k==1200 and np.all(action<4)
        assert np.array_equal(bit,sham if arm=='R400' else action==tr['goal'])
        # Üç bit. İlk ikisi eylem, sonuncusu gerçekten alınan puan.
        record[arm+'_iz']=np.packbits(np.stack([action>>1,action&1,bit],axis=0),axis=1)
    (folder/'bolum.json').write_text(json.dumps(meta,indent=2)+'\n')
    np.savez_compressed(folder/'ag.npz',**record)
    return i
