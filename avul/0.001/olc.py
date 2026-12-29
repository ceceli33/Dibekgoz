"""Açık, yerel deney. Tüm sayımlar yeniden eğitilen adaylardan gelir."""
import os,sys
from pathlib import Path
from subprocess import run
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'b10/kod'))
from karar10 import assess,choose,read,sha,dump,verify_models
from sinav10 import run as exam
def call(*args):
    run([sys.executable,'-B',*map(str,args)],check=True,cwd=root)
def report(t):
    print('01B',sum(t['ana']['gates']),'/ 6   |   REV9',sum(t['once']['gates']),'/ 6   |   ek sorular',sum(t['arastirma']),'/ 5')
    for code,label in [('move_new','İlk görüntü'),('140_gate','Dört ayrı yanıt'),
                       ('corrected','Düzeltme'),('avg_last','Ortak bellek'),
                       ('g3_acc','Görülmeyen ilişki'),('all_open','Geometrik okuma')]:
        v=t['ana']['values'][code]
        print(f"  {label:20} %{100*v['mean']:.3f}  [%{100*v['lo']:.3f}, %{100*v['hi']:.3f}]")
def main(strict=False):
    folder=root/'yerel'
    src=folder/'once';model=folder/'model';dev=folder/'pilot';end=folder/'sinav'
    dev.mkdir(exist_ok=False)
    verify_models(model)
    identical=True
    def compare(path,reference):
        nonlocal identical
        ok=sha(path)==sha(reference)
        if not ok:
            identical=False
            print('Farklı üretildi',path.relative_to(root),flush=True)
            if strict:raise RuntimeError(str(path))
    if read(src/'yerel.json')!=read(root/'b9/tur/12_egit.json'):
        compare(src/'yerel.json',root/'b9/tur/12_egit.json')
    if read(model/'yerel.json')!=read(root/'b10/agirliklar.json'):
        compare(model/'yerel.json',root/'b10/agirliklar.json')
    call('b10/kod/akis_kontrol.py',model,dev/'akis.json')
    compare(dev/'akis.json',root/'b10/gelisim/akis.json')
    for j,tags in enumerate([['avul9c','avul10','guven9b','guven10','ortak9b','ortak10'],
                             ['avul9c','avul10','guven9b','guven10','ortak9b','ortak10','serbest9','serbest10'],[]]):
        call('b10/kod/deneme10.py',src,model,j,dev,*tags)
        compare(dev/f'{j}.json',root/f'b10/gelisim/{j}.json')
    selection=choose(read(dev/'2.json'))
    dump(dev/'secim.json',selection)
    compare(dev/'secim.json',root/'b10/secim.json')
    frozen=read(root/'b10/secim.json')['secim']
    print('Yerel seçim',selection['secim'],'Dondurulmuş sınav sürümü',frozen,flush=True)
    if selection['secim']!=frozen:
        print('UYARI · Geliştirme seçimi farklı çıktı. Karşılaştırma için ilan edilen 0.001 bileşenleri korunuyor.')
    pieces=[]
    for p in (3,4):
        exam(src,model,end,p)
        local=read(end/f'{p}_karar.json')
        assert local==assess(read(end/f'{p}.json'))
        report(local)
        pieces.append(local)
        for suffix in ('','_imza','_karar','_ek'):
            name=f'{p}{suffix}.json'
            compare(end/name,root/'b10/son'/name)
    common=[a and b for a,b in zip(*(q['ana']['gates'] for q in pieces))]
    outcome={'ortak':common, 'iki_sinav_gecti':all(common),'referansla_birebir':identical,
             'yerel_secim':selection['secim'],'puanlanan':frozen}
    dump(folder/'karar.json',outcome)
    print('İki sınavda da geçen madde',sum(common),'/ 6',flush=True)
    print('Referansla karşılaştırılan eğitim özetleri, pilot ve sınav dosyaları birebir aynı mı?',identical)
    if not all(common):print('Bu denemede 01B geçilmedi.')
if __name__=='__main__':main('--birebir' in sys.argv)
