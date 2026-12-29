"""Tek paket ve paket dizileri için donmuş görsel kodlayıcı."""
from banka7 import o,np,ROOT

def packet_h(i,packets):
    # 28 baytlar bağımsız çözülür. Dünya, stil veya kimlik dizinine bakılmaz.
    p=packets.reshape(-1,28)
    assert p.dtype==np.uint8 and (p[:,12:]==136).all()
    v=o.d.duyu.decode_batch(p,4)[:,:24].astype('f',copy=False)
    with np.load(ROOT/'b2/sonuc'/f'{i:02}'/'ag.npz') as f:
        enc,norm,ext=o.revive(i,'B',f)
    z=enc.visual((o.sensor(v,False)-norm[0])/norm[1],(v-ext[0])/ext[1])[0]
    with np.load(ROOT/'b3/sonuc'/f'{i:02}'/'W.npz') as w:
        z=(z-w['avg'])@w['scale']
        a=w['w'][:1024].reshape(32,32)
        b=w['w'][1024:1056]
    return np.tanh(z@a+b).reshape(*packets.shape[:-1],32)
