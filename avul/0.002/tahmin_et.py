"""Üretilen ağırlıklarla tek bir 28 baytlık akışı çevrimiçi oku."""
import numpy as np

class Ogrenci:
    """Öğrenilmiş zaman bileşeni. Olay, doğru ya da etiket almaz."""
    def __init__(self,i):
        from temel import k, load
        self.gorme=k.t.packet_h
        self.i=i
        self.w=load(i,'ozgur')
        for a in self.w:a.setflags(write=False)
        self.history=[]

    def gozle(self,paket):
        import ozgur
        if not isinstance(paket,bytes) or len(paket)!=28 or paket[12:]!=bytes([136])*16:
            raise ValueError('Görsel 28 baytlık Bağlarca paketi bekleniyor.')
        x=self.gorme(self.i,np.frombuffer(paket,dtype='u1')[None,:])[0]
        self.history=(self.history+[x])[-ozgur._W:]
        return ozgur.predict(self.w,np.array(self.history,dtype='f')[None])[0,-1].copy()

def check():
    from temel import load,k
    import ozgur
    a=k.t.o.packets(False)
    rng=np.random.default_rng(174500)
    err=0.
    for i in range(12):
        raw=a[rng.integers(len(a),size=18)]
        model=Ogrenci(i)
        batch=ozgur.predict(load(i,'ozgur'),k.t.packet_h(i,raw)[None])[0]
        online=np.stack([model.gozle(bytes(x)) for x in raw])
        err=max(err,float(abs(online-batch).max()))
    assert err<1.e-5
    print('Tek tek 28 bayt okuma · 216 tahmin, en büyük fark',err)
if __name__=='__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent/'kit'))
    check()
