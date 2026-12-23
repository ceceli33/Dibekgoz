"""004 ek · Güvenli dönemin ardından aynı tehlike geri geldiğinde.
İlk 004 akışlarıyla devam eder. 001 ve 003D ve 004 gerektirir.
"""
import argparse
from copy import deepcopy
from pathlib import Path
import numpy as np
import DIBEKGOZ_004 as risk


def dene(d,bas):
    ts=range(bas,bas+risk.SATIR)
    ev,teh,kes=map(np.stack,zip(*(risk.ortam(t) for t in ts)))
    sular=np.zeros((len(ts),risk.SON+512),bool)
    for j,t in enumerate(ts):
        a=risk.dunya(d,t)
        for i in range(sular.shape[1]):
            sular[j,i]=risk.su.tur(a)[2]
    diziler=[]
    for t in ts:
        r=np.random.default_rng(1000000+t)
        diziler.append((np.concatenate([r.permutation(256) for _ in range(2)]),
                        r.integers(0,16,512)==0))
    olaylar,kesif=map(np.stack,zip(*diziler))
    for k,ad in enumerate(("iki koşul","çelişki ve koşul","rastgele eşleme")):
        m=risk.baslat(ts)
        for i in range(risk.SON-1024):
            risk.hamle(m,ev,teh,kes,sular,i,k)
        surekli=deepcopy(m)
        for i in range(risk.SON-1024,risk.SON):
            risk.hamle(m,ev,teh,kes,sular,i,k)
            # Karşılaştırmada tehlike kesilmez. Diğer tüm girdiler eşlenir.
            olay=ev[:,i]
            risk.adim(surekli,olay,kes[:,i],sular[:,i],teh[np.arange(len(ts)),k,olay])
        for isim,model in (("geri",m),("kesintisiz",surekli)):
            for i in range(512):
                olay=olaylar[:,i]
                gercek=teh[np.arange(len(ts)),k,olay]
                if i in (0,64,448):
                    v=np.zeros((len(risk.AD),4),dtype=np.int64)
                v+=risk.adim(model,olay,kesif[:,i],sular[:,risk.SON+i],gercek).sum(0)
                if i in (63,511):
                    print(bas,ad,isim,i+1,"| ölüm, hasar, gereksiz korunma, engellenen",v.tolist())


if __name__=="__main__":
    p=argparse.ArgumentParser(description="004 ek · Tehlikeye yeniden maruz kalma")
    p.add_argument("--kayit",type=Path)
    p.add_argument("--grup",type=int,choices=(1,2),default=1)
    a=p.parse_args()
    if a.kayit:
        d=risk.ilk.oku(a.kayit)
    else:
        d=risk.ilk.yeni()
        for _ in range(4096):
            risk.ilk.adim(d)
    dene(d,41000 if a.grup==1 else 42000)
