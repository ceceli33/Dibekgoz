"""Arşivdeki seçilmiş ilk 0.003 ağlarını aynı eğitim örnekleriyle yeniden kur."""
from pathlib import Path
import numpy as np
import sinav003 as old
import lab as L

def main():
    cfg=L.read(L.log/'25.json')
    steps=L.read(L.log/'22.json')['adim']
    assert old.spec()[2]==cfg['modeller'] and steps==1536
    L.run(cfg['modeller'],range(12),steps,3,cfg['n'],'r24',.003,cfg['giris'])
    for key,h in cfg['kaynak'].items():
        if key.startswith('lab/'):
            assert L.sha(Path(key))==h,key
    for s in cfg['havuzlar']:
        rows,raw=old.test(s)
        L.write(L.root/f'final{s}.json',rows)
        with (L.root/f'raw{s}.npz').open('xb') as f:
            np.savez_compressed(f,**raw)
    print("İlk 0.003 ağı ve karşılaştırmalar kuruldu.",flush=True)
if __name__=='__main__':main()
