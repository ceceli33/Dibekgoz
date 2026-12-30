"""Eski paketleri salt okunur denetle. Başvuru özetleri 0.003 DOSYALAR.sha256 kaydından."""
from pathlib import Path
import hashlib
import json
import os
import numpy as np

KOK = Path(__file__).resolve().parents[1]
ONCE = KOK/'once'
SABIT = {
    "lab/final4.json": "8166ef8ef13f60097d737ab424ce18d5fecef2c3c073d7b2bc17cedaf3c19325",
    "lab/final5.json": "0aad58d034acc92da25691f721bd4ffbc8d4d5ac78bcb1e2ff76698f0304f536",
    "lab/raw4.npz": "b4c021d0d6e286f0ed897c56097e853b546bab6dca8e62aa8336cefa18f4c493",
    "lab/raw5.npz": "200cc2a1e5363607eb305dac4c5006db5fcbbe00c8d86164dc80ec0118752f3f",
    "ozet/25.json": "22fa591297a58690fb7fcad04e7d0566172b340288a01eb08b9609b457b6e87d",
    "ozet/26.json": "71c2d964c23cd7d2d1711f2bd285482b8636c7e760158573eb5c293a8a06a51f",
    "ozet/27.json": "908d479f918491ed66965ed2270a59e6d27e5965056dd60ef258e9faae1bbb76",
    "ozet/28.json": "7082068c27e6d5ad6738b85048b938c9611a6067728d0ad732fe79563dff746e",
    "ozet/29.json": "f66fd11fe66b34841e82866f29553028c0e9a8e9475fb1e9b95c2e02e47775a5",
    "ozet/30.json": "6746a404337106d039e8ddac00b3d6385b691e99d06a85b2744374ac692f9019",
}


def oku(f):
    return json.loads(f.read_text(encoding='utf8'))


def dogrula(f, beklenen):
    if hashlib.sha256(f.read_bytes()).hexdigest() != beklenen:
        raise ValueError(f'Dosya değişmiş: {f}')


def manifest(kok, imza):
    f = kok/'MANIFEST.sha256'
    dogrula(f, imza)
    satir = f.read_text(encoding='utf8').splitlines()
    for kayit in satir:
        imza, yol = kayit.split('  ', 1)
        dogrula(kok/yol, imza)
    return len(satir)


def denetle():
    for ad, imza in SABIT.items():
        dogrula(ONCE/ad, imza)
    kilit = oku(ONCE/'ozet/25.json')
    for ad, imza in kilit['kaynak'].items():
        kok = ONCE if ad.startswith(('lab/', 'ozet/')) else KOK
        dogrula(kok/ad, imza)
    eski = oku(ONCE/'ozet/01.json')
    a, b = KOK/'avul/0.001', KOK/'avul/0.002'
    n1 = manifest(a, eski['temel'])
    n2 = manifest(b, eski['ikinci'])
    temel = Path(os.environ['AVUL001']).resolve()
    ikinci = Path(os.environ['AVUL002']).resolve()
    for yol, paket, imza in [(temel, a, eski['temel']), (ikinci, b, eski['ikinci'])]:
        if yol != paket.resolve():
            manifest(yol, imza)
    for j in (3, 4):
        for ek in ('', '_karar', '_imza', '_ek'):
            ad = f'{j}{ek}.json'
            dogrula(temel/'yerel/sinav'/ad, hashlib.sha256((a/'b10/son'/ad).read_bytes()).hexdigest())
    for i, imza in enumerate(oku(a/'b10/agirliklar.json')['akis10']):
        dogrula(temel/'yerel/model/akis10'/f'{i:02}.npz', imza)
    for i, imza in enumerate(oku(b/'kayit/kilit.json')['agirlik']):
        dogrula(Path(os.environ['AG002'])/f'{i:02}.npz', imza)
    if Path(os.environ['DENEY']).resolve() != (ONCE/'lab').resolve():
        raise ValueError('DENEY eski karar klasörünü göstermeli')
    from sayim import dogrula as say
    toplam = 0
    for s in kilit['havuzlar']:
        kayit = oku(ONCE/f'ozet/{22+s}.json')
        dogrula(ONCE/f'lab/p{s}.npy', kayit['havuz'])
        puanlar = say(s)
        for model in kilit['modeller']:
            np.testing.assert_allclose(puanlar[model], kayit['sonuclar'][model]['alan'],
                                       rtol=0, atol=1e-12, equal_nan=False)
            toplam += kilit['ogrenci'] * kilit['n'] * len(kilit['baraj'])
    return {'manifest_001': n1, 'manifest_002': n2, 'kilit_003': len(kilit['kaynak']),
            'yeniden_sayilan': toplam, 'degisen': 0}


if __name__ == '__main__':
    print(json.dumps(denetle()))
