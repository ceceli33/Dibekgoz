"""Geliştirme sonucu ve sınav malzemesi için içerik özetleri."""
from temel import *
def items():
    return {p.name:sha(p) for p in sorted(KIT.iterdir()) if p.suffix=='.py' or p.name=='PLAN.md'}
def manifest():
    dev=read('rapor/1.json')
    n=dev['sira'][0]
    assert n=='ozgur' and dev['ozet'][n]['gec']
    files=[OUT/'agirlik'/n/f'{i:02}.npz' for i in range(12)]
    for i,f in enumerate(files):assert sha(f)==read(f'egitim/{n}/{i:02}.json')[2]
    return dict(aday=n,kaynak=items(),agirlik=[sha(p) for p in files],
                pilot=[sha(OUT/f'rapor/{i}.json') for i in [0,1]],
                sinav=[3,4],ilk_tohum=[90730000,90740000],cift=640,baslangic=12,
                esik='iki havuzda her iki sınıfta da en az 6144/7680, ikiz alt uç > 0,50 ve n+ >= 8, önceki 6/6')
def check():
    m=read('kilit.json')
    assert m==manifest()
    return m
if __name__=='__main__':
    assert not any((OUT/f'havuz/{i}.json').exists() for i in (3,4))
    write('kilit.json',manifest())
    print(sha(OUT/'kilit.json'))
