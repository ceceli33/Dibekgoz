from kayit import np,json,Path,rec,h,hashlib,bar
from functools import lru_cache
import ortam,cca4,temsil
eski=Path('../av004')
def oku(f):
    with np.load(f,allow_pickle=False) as z:return dict(z)
def val(t):return json.loads(Path('tur/%02d.json'%t).read_text())['bulgu']
def shaok(f):
    for r in Path(f).read_text().splitlines():
        checksum,path=r.split('  ',1)
        assert h(path)==checksum,path
def kontrol(k):
    results={}
    for name in 'va':
        seen=set()
        counts=[]
        fs=[eski/f'veri/b{i}.npz' for i in range(7)]+[Path(f'veri/b{i}.npz') for i in range(k+1)]
        for f in fs:
            with np.load(f) as z:a=z[name]
            ids={hashlib.sha256(v.tobytes()).digest() for v in a}
            assert len(ids)==len(a) and not seen.intersection(ids),f
            seen|=ids;counts.append(len(ids))
        results[name]=counts
    return results
def dogru(a):return a[...,0]==a[...,1]
def oran(a):return dogru(a).mean(axis=-1)*100
def ilk():
    shaok('on.sha256');shaok('f.sha')
    x=json.loads((eski/'taban.json').read_text())
    assert bar.tolist()==[90,90,90,90,80,80,85,80,85,80]
    rec(1,'Önceki 0.004 ve değişmeyen eşikler',baraj=bar,taban={k:100*np.mean(v)/256 for k,v in x.items()})
    b=oku('veri/b0.npz')
    assert (b['v'][:,:,12:]==136).all() and (b['a'][:,:,:12]==136).all()
    rec(2,'28 bayt ve nötr bölüm denetimi',v=b['v'].shape,a=b['a'].shape)
    rec(3,'Önceki yedi ve yeni üç bankada tam kayıt taraması',benzersiz=kontrol(2))
    for m in (0,1):
        a=oku('ara/f0.npz')['xy'[m]]
        assert np.isfinite(a).all()
        rec(4+m,'Yeni duyusal etkinliklerin boyutu ve dağılımı',duyu='va'[m],boyut=a.shape,degisken=np.sum(a.std(0)>1e-6),ozet=hashlib.sha256(a.tobytes()).hexdigest())
if __name__=='__main__':ilk()
