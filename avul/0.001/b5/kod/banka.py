"""01B REV5. Sınav bankası. Paket ayrıklığı dışında seçim ölçütü yok."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
DST=HERE/'girdi.npz'
sys.path.insert(0,str(ROOT/'b4/kod'))
import ortam4 as o
np=o.np

def codes(pkt):
    assert pkt.dtype==np.uint8 and pkt.shape[-1]==28
    assert np.all(pkt[...,12:]==136)
    return set(map(bytes,pkt.reshape(-1,28)))

def prior():
    old=np.load(ROOT/'b2/girdi/sekil.npy',allow_pickle=False)
    b2=np.full(old.shape[:-1]+(28,),136,'u1')
    b2[...,:12]=old
    refs={'eğitim':codes(o.packets(False)), 'REV2':codes(b2),
          'REV3':codes(np.load(ROOT/'b3/paket.npy',allow_pickle=False))}
    for k,path in [('REV3 ek','b3/ek/kayit/yeni.npz'),('REV4','b4/yeni.npz'),
                   ('REV4 ek','b4/ek/sonuc/ekgirdi.npz')]:
        with np.load(ROOT/path,allow_pickle=False) as f:refs[k]=codes(f['pkt'])
    return refs
