"""AVUL 0.005 REV10. Kayıtların hızlı sayımı veya baştan CPU deneyi."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'0.004'
SRC=HERE/'src'
sys.dont_write_bytecode=True
sys.path.insert(0,str(SRC))

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(folder):
    lines=(folder/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines()
    for row in lines:
        digest,path=row.split('  ',1)
        p=folder/path
        if not p.resolve().is_relative_to(folder) or p.is_symlink() or sha(p)!=digest:
            raise ValueError('Kaynak değişmiş '+path)
    print(folder.name,'• bütünlüğü doğrulanan dosya',len(lines),flush=True)

def quick():
    import counts
    reference=counts.review(HERE)
    old=counts.read(HERE/'kayit/ortak.json')
    baseline=counts.read(BASE/'kayit/sayim.json')
    for t in 'AB':assert old[t]['rows']==baseline[t]['ana']
    steps=counts.read(HERE/'kayit/turlar.json')
    assert len(steps)==100
    last=None
    for n,row in enumerate(steps,1):
        assert row['tur']==n and row['onceki']==last
        last=row['sha256']
    assert steps[3]['ozet']['baraj']==list(counts.OLD+counts.NEW)
    for name,d in steps[-1]['ozet']['kollar'].items():
        v=reference['AB'][name]
        assert (v['n'],v['correct'],v['passed'])==(d['n'],d['dogru'],d['hedef'])
    print('İlk on alan • kayıtlı doğru',sum(sum(row) for t in 'AB' for row in old[t]['rows']),'/ 61440')
    counts.show(reference,'KAYIT • sayım kontrolü, eğitim yapılmadı')

def full(out,workers):
    os.environ['AVUL_OUT']=str(out)
    os.environ['AVUL_BASE']=str(out/'base')
    for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
        os.environ[key]='1'
    import numpy as np
    if np.__version__!='2.3.5':raise ValueError('Gerekli sürüm numpy==2.3.5')
    import pipeline as p
    import build,score,counts
    print('Çalışma dizini',out,'• süreç',workers,flush=True)
    subprocess.run([sys.executable,'-Bu',str(SRC/'base_public.py'),str(out/'base'),
                    '--workers',str(workers)],check=True)
    build.train(out/'base/train.npy',out/'models',workers)
    p.train(workers)
    p.lock()
    p.banks(workers)
    p.exam(workers)
    args=score.primary()
    print('Ana hüküm kaydedildi. Ek ve tarihsel ölçümler başlıyor.',flush=True)
    p.evaluate(workers,range(2,8))
    measurement=score.additional(*args)
    counts.show(measurement,'YENİ ÖLÇÜM • sıfırdan eğitim ve sınav')
    p.check()
    import iz
    exact=iz.verify(out)
    # 0.005 karşılaştırma kayıtları öğrenene veya puanlayıcıya verilmez.
    records=counts.review(HERE)
    tables={key:counts.read(HERE/f'kayit/{key}.json') for key in 'ABCD'}
    tables.update(counts.read(HERE/'kayit/gecmis.json'))
    diffs=[k for k in tables if args[1][k]!=tables[k]]
    if diffs or measurement!=records or args[0]!=counts.read(HERE/'kayit/ortak.json'):
        raise SystemExit('Kayıtla fark var. Ayrıntılar sayim.json ve ozet.json içinde. Farklı havuzlar '+str(diffs))
    if not exact:raise SystemExit('Sınav sayımları ve kararlar aynı. Model dosyaları bayt düzeyinde farklı.')
    print('EŞLEŞTİ • eski kararlar, ana ve ek havuzlar, karşılaştırmalar, geçmiş denetimi',flush=True)

def main():
    if not __debug__ or sys.version_info<(3,11):
        raise SystemExit('Python 3.11+ kullanın ve -O seçeneğini kapatın.')
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument('--hizli',action='store_true',help='Kaydı doğrula, yeni eğitim yapma')
    mode.add_argument('--tam',action='store_true',help='Tüm 84 ağı yeniden eğit ve değerlendir')
    cli.add_argument('--cikti',type=Path,help='Tam deney için yeni dizin')
    cli.add_argument('--islem',type=int,default=min(4,os.cpu_count() or 1),help='Paralel süreç sayısı')
    args=cli.parse_args()
    if args.islem<1:cli.error('Süreç sayısı pozitif olmalı.')
    if sha(BASE/'MANIFEST.sha256')!='e723c8cb3639996d7f33f89ad7d7584d08336f38b678a90ba0e08677e43dc19f':
        raise ValueError('0.004 REV2 özeti uyuşmuyor.')
    for folder in (BASE,HERE):verify(folder)
    if args.hizli:
        quick()
    else:
        if args.cikti:
            out=args.cikti.resolve()
            out.mkdir(parents=True,exist_ok=False)
        else:
            out=Path(tempfile.mkdtemp(prefix='avul005-')).resolve()
        full(out,args.islem)

if __name__=='__main__':main()
