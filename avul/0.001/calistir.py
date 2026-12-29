"""Dibekgoz · AVUL 0.001. Varsayılan işlem kayıtlı ölçümleri yeniden puanlar."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys,tempfile,time
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
if not __debug__:raise SystemExit('Denetimler için Python -O kullanmayın.')
ROOT=Path(__file__).resolve().parent
def integrity():
    files=[]
    for line in (ROOT/'MANIFEST.sha256').read_text('utf-8').splitlines():
        digest,name=line.split('  ',1)
        path=ROOT/name
        if not path.resolve().is_relative_to(ROOT) or path.is_symlink():
            raise ValueError('Geçersiz girdi yolu')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Girdi farklı veya eksik. {name}')
        files.append(name)
    return files
def quick():
    from olc import report
    from karar10 import read,choose,assess,build,verify
    import numpy as np
    print('Kayıtlı ölçümlerin denetimi · Eğitim yapılmıyor.',flush=True)
    verify()
    build(5)
    assert choose(read(ROOT/'b10/gelisim/2.json'))==read(ROOT/'b10/secim.json')
    for j in (3,4):
        rows=read(ROOT/f'b10/son/{j}.json')
        x=assess(rows)
        assert x==read(ROOT/f'b10/son/{j}_karar.json')
        print('Havuz',j)
        report(x)
        print('AUC · toplu',round(x['ek']['auc']['mean'],4),'· dizi içi',
              round(read(ROOT/f'b10/son/{j}_ek.json')['stats']['ic']['mean'],4))
    subprocess.run([sys.executable,'-B',str(ROOT/'b10/uzman/akis_denetim.py')],cwd=ROOT,check=True)
    print('Kayıtlı kararlar yeniden hesaplandı.',flush=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    modes=ap.add_mutually_exclusive_group()
    modes.add_argument('--tam',action='store_true',help='Bütün eğitimler, geliştirme, iki sınav ve karşılaştırma')
    modes.add_argument('--ornek',action='store_true',help='Öğrenci 00 ve ilk 3B örnek için gereken ağırlıkları üret')
    ap.add_argument('--birebir',action='store_true',help='Başvuru dosyalarıyla sayısal farkta dur')
    ap.add_argument('--islem',type=int,default=min(4,os.cpu_count() or 1),choices=range(1,13))
    ap.add_argument('--cikti',type=Path,help='Yeni bir klasör. Varsayılan sistemin geçici klasöründe yeni bir kopyadır.')
    args=ap.parse_args()
    files=integrity()
    if not (args.ornek or args.tam):
        quick()
        return
    if args.cikti:
        dst=args.cikti.resolve()
        dst.mkdir(parents=True,exist_ok=False)
    else:dst=Path(tempfile.mkdtemp(prefix='avul-0001-'))
    for name in files+['MANIFEST.sha256']:
        p=dst/name
        p.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(ROOT/name,p)
    (dst/'yerel').mkdir()
    os.environ['JOBS']=str(args.islem)
    print('Yerel kopya',dst,flush=True)
    start=time.monotonic()
    def go(file,*args):
        print(f'[{time.monotonic()-start:.0f} sn] {file}',flush=True)
        subprocess.run([sys.executable,'-B',file,*args],cwd=dst,check=True)
    n='1' if args.ornek else '12'
    go('kur_alt.py','--adet',n)
    go('kur_orta.py','--adet',n,*(['--strict'] if args.birebir else []))
    go('ornek_3b.py','yerel/ornek.json')
    same=(dst/'yerel/ornek.json').read_bytes()==(ROOT/'ornek.json').read_bytes()
    print('3B örnek dosyası birebir aynı mı?',same,flush=True)
    if args.birebir and not same:raise ValueError('3B örnekte sayısal fark var.')
    if args.tam:
        go('egitim.py')
        go('olc.py',*(['--birebir'] if args.birebir else []))
    print(f'Tamamlandı · {time.monotonic()-start:.0f} saniye · {dst/"yerel"}')
if __name__=='__main__':main()
