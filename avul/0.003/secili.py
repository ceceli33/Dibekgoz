"""Seçilen modeli yeniden eğit. Sınav dosyaları eğitim sürecinde üretilmez."""
from concurrent.futures import ProcessPoolExecutor
import os
import olc as o
def one(i):
    task=o.config(o.read(o.S/'22.json')['secim'],i)
    name=f'model{i:02}'
    a=o.create(task,False)
    o.store(name,a)
    print('REV2 öğrenci',i+1,'/ 12',flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ['JOBS'])) as pool:
        list(pool.map(one,range(12)))
