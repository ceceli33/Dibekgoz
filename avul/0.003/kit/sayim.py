"""Ham isabetlerin bağımsız sayımı. Kayıtlar yalnız dogrula çağrıldığında okunur."""
import json
import math
import os
from pathlib import Path
import numpy as np


def _kontrol(ok, yer):
    if not ok:
        raise ValueError('Bağımsız isabet sayımında uyuşmazlık · '+yer)


def _esit(a, b):
    return isinstance(a, (int, float)) and not isinstance(a, bool) and math.isclose(a, b, rel_tol=0., abs_tol=1e-12)


def _say(x, q, ad, s, i):
    yer=f'{s}/{ad}/{i}'
    _kontrol(np.all(x[:7]==x[:7,:1]), yer+' yinelenen alanlar')
    ilk, son, istek, tum = x[7]
    _kontrol(np.array_equal((ilk & ~istek) | (tum & istek), son), yer+' istek kararı')
    def adet(v):
        return int(np.count_nonzero(v))
    n=ilk.size
    ras=np.random.default_rng([400908,s,i]).permutation(istek)
    c=dict(n=n, ilk=adet(ilk), son=adet(son), yanlis=adet(~ilk), talep=adet(istek),
           hepsi=adet(tum), duzelen=adet(son & ~ilk), bozulan=adet(ilk & ~son),
           hep_duzelir=adet(tum & ~ilk), rastgele=adet((ras & tum) | (~ras & ilk)))
    for k,v in c.items():
        _kontrol(_esit(q.get(k),v), yer+' '+k)
    bek=(c['ilk']*(n-c['talep'])+c['talep']*c['hepsi'])/n
    _kontrol(_esit(q.get('rast_beklenti'),bek),yer+' rast_beklenti')
    _kontrol(q.get('i',i)==i and q.get('model',ad)==ad, yer+' sıra')
    alan=[adet(row[0])/n for row in x[:7]]
    alan.append(c['duzelen']/c['yanlis'] if c['yanlis'] else 0.)
    _kontrol(len(q['alan'])==8 and all(_esit(a,b) for a,b in zip(q['alan'],alan)), yer+' alan')
    _kontrol(_esit(q.get('ortalama'),math.fsum(alan)/8), yer+' ortalama')
    if 'egri' in q:
        _kontrol(len(q['egri'])==5 and _esit(q['egri'][3],alan[6]), yer+' üç örnek')
    return alan


def dogrula(s):
    """Her öğrenciye aynı ağırlığı ver. Sekizinci payda ilk yanlışların tamamıdır."""
    _kontrol(s in (4,5),'havuz')
    root=Path(os.environ.get('DENEY','lab'))
    rows=json.loads((root/f'final{s}.json').read_text(encoding='utf-8'))
    sonuc={}
    with np.load(root/f'raw{s}.npz',allow_pickle=False) as raw:
        _kontrol(rows and sorted(rows)==sorted(raw.files),'model listesi')
        for ad,ogrenciler in rows.items():
            arr=raw[ad]
            _kontrol(arr.shape==(12,8,4,256) and arr.dtype==np.bool_ and len(ogrenciler)==12,ad+' biçim')
            mat=[_say(arr[i],q,ad,s,i) for i,q in enumerate(ogrenciler)]
            sonuc[ad]=[math.fsum(col)/12 for col in zip(*mat)]
    return sonuc
