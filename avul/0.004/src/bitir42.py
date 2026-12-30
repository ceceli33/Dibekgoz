"""Son sayım, kilitli kararların yeniden üretimi, eski kayıt ve karar."""
import subprocess,sys,os
from son42 import *
from say42 import say
def main():
    check()
    rows={}
    for i,t in enumerate('AB',51):
        a=say('sonuc/'+t+'.npz')
        r=val(i)
        assert all(a[k]==r[k] for k in ('adet','gecis','alan'))
        assert abs(a['ortalama']-r['ortalama'])<1.e-10
        rows[t]=a
    rec(57,'Bağımsız tamsayı sayımı',**rows)
    count=0
    for k,t in [(3,'A'),(5,'B')]:
        out=kos(k);saved=oku('sonuc/'+t+'.npz')
        assert set(out)==set(saved)
        for name,z in out.items():
            assert np.array_equal(z,saved[name]),name
            if name!='kapi':count+=z[...,1].size
    rec(58,'Ağırlıklardan tekrar ve bütün kararların karşılaştırması',kararlar=count,fark=0)
    shaok('on.sha256')
    once=json.loads(Path('koruma.json').read_text())
    assert once['alan']==8
    rec(59,'0.003 REV2 koruma kontrolü',**once)
    check()
    rec(60,'Önceden belirlenen ortak karar',gecis=all(a['gecis'] for a in rows.values()),
        ortak_gecen=[i+1 for i in range(10) if all(a['alan'][i] for a in rows.values())],
        ana_karar=61440,toplam_dogru=sum(sum(a['adet']) for a in rows.values()),
        ortalama=np.mean([a['ortalama'] for a in rows.values()]))
    print(val(60))
if __name__=='__main__':main()
