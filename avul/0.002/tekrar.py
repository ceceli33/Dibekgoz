"""AVUL 0.002. Doğrulama için Python 3.12 ve NumPy 2.3.5."""
import sys,os,json,hashlib,subprocess,argparse,tempfile,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
KIT=HERE/'kit'
REF=HERE/'kayit'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def verify():
    if not __debug__:raise RuntimeError('Python denetimlerini açık bırakın.')
    for line in (HERE/'MANIFEST.sha256').read_text().splitlines():
        signature,name=line.split('  ',1)
        f=HERE/name
        assert f.resolve().is_relative_to(HERE) and not f.is_symlink() and sha(f)==signature,name
    m=read(REF/'kilit.json')
    assert sha(KIT/'PLAN.md')==(HERE/'onkayit.sha256').read_text().split()[0]
    for f,v in m['kaynak'].items():assert sha(KIT/f)==v
    assert [sha(REF/f'rapor/{i}.json') for i in [0,1]]==m['pilot']
    for i in m['sinav']:
        z=read(REF/f'rapor/{i}.json')['ozet'][m['aday']]
        assert z['gec']==(min(z['isabet'])>=6144 and z['n']==7680 and z['ikiz'][1]>.5 and z['ikiz'][3]>=8)
        print('Kayıtlı havuz',i,'değişim ve hata isabetleri',z['isabet'],'payda',z['n'],'geçti',z['gec'],flush=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tam',action='store_true',help='Temel sürümden başlayarak eğit ve iki nihai havuzu yeniden ölç')
    ap.add_argument('--hazir',type=Path,help='Önceden --tam ile üretilmiş 0.001 çalışma dizini. Yerel tekrar için.')
    ap.add_argument('--cikti',type=Path,help='Yeni dizin yolu')
    ap.add_argument('--islem',type=int,choices=range(1,13),default=2)
    ap.add_argument('--birebir',action='store_true',help='Dosya farkında dur')
    args=ap.parse_args()
    verify()
    if not args.tam and not args.hazir:
        print('Yalnız arşiv bütünlüğü ve kayıtlı kararlar kontrol edildi. Eğitim için --tam kullanın.')
        return
    if args.cikti:
        work=args.cikti.resolve()
        work.mkdir(exist_ok=False,parents=True)
    else:work=Path(tempfile.mkdtemp(prefix='avul-002-'))
    old=args.hazir.resolve() if args.hazir else work/'temel'
    out=work/'deney'
    print('Çalışma klasörü',work,flush=True)
    env=dict(os.environ,AVUL001=str(old),AVUL002=str(out),JOBS=str(args.islem),
             OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
    def go(file,*x):
        print('Çalışıyor',Path(file).name,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(file),*map(str,x)],env=env,cwd=work,check=True)
    if not args.hazir:
        go(HERE.parent/'0.001'/'calistir.py','--tam','--islem',args.islem,'--cikti',old)
    # Eski sürümün tam tekrar kaydını ve tüm kaynakları kit/temel.py denetler.
    def pool(j):
        (out/'havuz').mkdir(exist_ok=True,parents=True)
        shutil.copyfile(REF/f'havuz/{j}.json',out/f'havuz/{j}.json')
    go(HERE/'denetim_test.py')
    pool(0)
    go(KIT/'temel.py',0,4,'iz','geri','bag','guven','ozgur')
    go(KIT/'ikiz.py',0,'iz','geri','bag','guven','ozgur')
    top=read(out/'rapor/0.json')['sira'][:2]
    if top!=['ozgur','bag']:raise RuntimeError('Yerel pilot farklı adaylar seçti. Sınav açılmadı.')
    pool(1)
    go(KIT/'temel.py',4,12,*top)
    go(KIT/'ikiz.py',1,*top)
    go(KIT/'kilit.py')
    go(HERE/'tahmin_et.py')
    for j in (3,4):pool(j)
    go(KIT/'sinav.py')
    go(HERE/'sayim.py',out)
    for path in ['kilit.json']+[f'rapor/{j}.json' for j in (0,1,3,4)]:
        ok=sha(out/path)==sha(REF/path)
        print(path,'birebir aynı mı?',ok)
        if args.birebir and not ok:raise ValueError('Sayısal fark '+path)
    for j in (3,4):
        if not read(out/f'rapor/{j}.json')['ozet']['ozgur']['gec']:
            raise SystemExit('Bu tekrarda %80 ve ikiz sıralama koşulları birlikte geçilmedi.')
    print('İki sınav ve eski altı ölçüt doğrulandı.',out)
if __name__=='__main__':main()
