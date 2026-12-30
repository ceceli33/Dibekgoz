"""AVUL 0.003 REV2 • kaynak kodundan yeniden eğitim ve ölçüm."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_text(encoding='utf-8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def check():
    require(__debug__,'Python -O kullanmayın.')
    for line in (HERE/'MANIFEST.sha256').read_text().splitlines():
        code,name=line.split('  ',1)
        f=HERE/name
        require(f.resolve().is_relative_to(HERE) and not f.is_symlink() and sha(f)==code,name)
    records=read(HERE/'kayit/turlar.json')
    lock=records['25']
    for name,code in lock['dosyalar'].items():
        if not name.startswith(('cal/','sonuc/')):require(sha(HERE/name)==code,name)
    results=read(HERE/'kayit/sayim.json')
    def mean(a):return sum(a)/len(a)
    for s in [4,5]:
        for k,rows in results[str(s)].items():
            label=records[str(22+s)][k]
            require(len(rows)==12,'Öğrenci sayısı')
            vals=[]
            for row in rows:
                require(row['son']==row['ilk']+row['duzelen']-row['bozulan'],'Son yanıt sayısı')
                require(0<=row['ilk']<256 and 0<=row['duzelen']<=256-row['ilk'],'İlk hatalar')
                require(len(row['isabet'])==7 and all(0<=a<=256 for a in row['isabet']),'İsabet')
                vals.append([a/256 for a in row['isabet']]+[row['duzelen']/(256-row['ilk'])])
            v=[mean(x) for x in zip(*vals)]
            require(all(math.isclose(a,b,abs_tol=1e-12) for a,b in zip(v,label['alan'],strict=True)),'Alan uyuşmuyor')
            ok=[a>=b for a,b in zip(v,lock['baraj'],strict=True)]
            require(ok==label['gecti'] and math.isclose(mean(v),label['puan'],abs_tol=1e-12),'Karar uyuşmuyor')
            require((all(ok) and mean(v)>=lock['ortalama'])==label['sekiz'],'Barajlar uyuşmuyor')
            print('Kayıt',s,k,'alanlar',[round(100*x,2) for x in v],'ortalama',round(100*mean(v),2),flush=True)
    return records
def extract(records,root,upto):
    root.mkdir(exist_ok=True,parents=True)
    for i in range(1,upto+1):
        (root/f'{i:02}.json').write_text(json.dumps(records[f'{i:02}'],ensure_ascii=False,indent=1),encoding='utf-8')
def run(args,records):
    work=Path(args.cikti).resolve() if args.cikti else Path(tempfile.mkdtemp(prefix='avul003-'))
    if args.cikti:work.mkdir(parents=True,exist_ok=False)
    print('Yeni çalışma dizini',work,flush=True)
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
             JOBS=str(args.islem),PYTHONDONTWRITEBYTECODE='1')
    for key in ('AVUL001','AVUL002','AG002','DENEY','OZET','PYTHONPATH'):env.pop(key,None)
    def go(script,*options,cwd=work):
        print('Çalışıyor',Path(script).name,*options,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(script),*map(str,options)],env=env,cwd=cwd,check=True)
    for old in ('0.001','0.002'):
        shutil.copytree(HERE.parent/old,work/'avul'/old,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ['kit','src']:
        shutil.copytree(HERE/name,work/name,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('PLAN.md','PLAN_REV2.md','plan.sha256','onkayit.sha256'):
        shutil.copyfile(HERE/name,work/name)
    base=Path(args.temel).resolve() if args.temel else work/'temel_kosu'
    if not args.temel:
        go(work/'avul/0.002/tekrar.py','--tam','--cikti',base,'--islem',args.islem,'--birebir')
    env.update(AVUL001=str(base/'temel'),AVUL002=str(work/'avul/0.002'),
               AG002=str(base/'deney/agirlik/ozgur'),PYTHONPATH=os.pathsep.join([str(work/'kit'),str(work/'src')]))
    old=work/'once'
    extract(read(HERE/'kayit/once.json'),old/'ozet',30)
    (old/'lab').mkdir()
    go(work/'kit/bankalar.py',6,cwd=old)
    go(HERE/'kur.py',cwd=old)
    env.update(DENEY=str(old/'lab'),OZET=str(old/'ozet'))
    go(work/'src/guvence.py')
    (work/'cal').mkdir()
    go('src/veri.py',4)
    if args.arama:
        for m in ['ilk','gorme','akis','pilot','deneme','cesitle','uyum','birles','odak','aday','olc']:
            go('src/'+m+'.py')
    else:
        extract(records,work/'sonuc',24)
        go('src/cesitle.py')
        go('-c','import gorme; gorme.features(0,21)')
        go(HERE/'secili.py')
    print('Yeni sınav havuzlarını açmadan önce dosyalar doğrulanıyor.',flush=True)
    for name,h in records['25']['dosyalar'].items():
        require(sha(work/name)==h,'İlk ayrışma '+name)
    go('src/sonuc32.py')
    for j in range(25,31):
        r=read(work/f'sonuc/{j}.json')
        require(r==records[str(j)],f'{j}. tur arşivden farklı')
        if j in (26,27):
            print('Tekrar',j,'alanlar',[round(x*100,2) for x in r['aday']['alan']],'ortalama',round(100*r['aday']['puan'],2),flush=True)
    print('İki sınav, ek kontroller ve karar sayısal olarak kayıtla aynı.',flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    mode=a.add_mutually_exclusive_group()
    mode.add_argument('--hizli',action='store_true',help='Kayıtlı sayılardan puanları doğrula')
    mode.add_argument('--tam',action='store_true',help='Seçilen modelleri eğit ve sınavları yeniden ölç')
    mode.add_argument('--arama',action='store_true',help='REV2 geliştirme ve aday seçimi dahil 30 aşamayı yeniden çalıştır')
    a.add_argument('--islem',type=int,choices=range(1,13),default=2)
    a.add_argument('--temel',help='Varsa 0.002 tekrar.py --tam --birebir ile üretilen kök dizin')
    a.add_argument('--cikti',help='Henüz var olmayan yeni çalışma dizini')
    opts=a.parse_args()
    rec=check()
    if opts.tam or opts.arama:run(opts,rec)
    else:print('Yalnızca kayıtlar doğrulandı. Yeni ölçüm için --tam kullanın.')
