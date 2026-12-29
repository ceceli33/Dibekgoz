"""01B REV7. Sınav bankası. Paket ayrıklığı dışında seçim ölçütü yok."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
DST=HERE/'girdi.npz'
# Eski ayrik.py içindeki 'akim' adı REV3'e aittir.
# Yeni modül eski betiklerin arama sırasını kalıcı olarak değiştirmez.
_paths=sys.path.copy()
_prev=sys.modules.pop('akim',None)
try:
    sys.path.insert(0,str(ROOT/'b4/kod'))
    import ortam4 as o
finally:
    sys.path[:]=_paths
    if _prev is not None:sys.modules['akim']=_prev
    else:sys.modules.pop('akim',None)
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
                   ('REV4 ek','b4/ek/sonuc/ekgirdi.npz'),('REV5','b5/girdi.npz'),
                   ('REV6','b6/girdi.npz')]:
        with np.load(ROOT/path,allow_pickle=False) as f:refs[k]=codes(f['pkt'])
    for k,path in [('ilk kartlar','revB/kart.npy'),('önceki görme','rev2/veri/goz.npy')]:
        raw=np.load(ROOT/path,allow_pickle=False)
        prior_bank=np.full(raw.shape[:-1]+(28,),136,'u1')
        prior_bank[...,:12]=raw
        refs[k]=codes(prior_bank)
    return refs

def style(j,seen):
    block=np.full((4,4,28),136,'u1')
    for s in range(4):
        mask=o.fresh(s,j)
        for c in range(4):
            pic=((1-mask)[:,:,None]*o.d.duyu.PAL[c]).astype('u1')
            block[c,s,:12]=o.d.convert(pic)[0]
            if bytes(block[c,s]) in seen:return None
    return block

def validate(pkt,ids):
    assert pkt.shape==(4,4,32,28) and len(codes(pkt))==512
    assert ids.shape==(32,) and ids[0]>=21000000 and (np.diff(ids)>0).all()
