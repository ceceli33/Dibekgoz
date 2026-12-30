"""Dibekgoz, AVUL 0.006 REV1. Girdi depoya göre çözülür. Çıktı yeni dizine gider."""
from pathlib import Path
import os,sys,subprocess,hashlib,shutil,argparse,json
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_text(encoding='utf-8'))
def check(folder):
    for line in (folder/'MANIFEST.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);f=folder/name
        if not f.resolve().is_relative_to(folder) or f.is_symlink() or sha(f)!=digest:
            raise ValueError('Beklenmeyen dosya '+name)
def run(cwd,script,*args):
    env=dict(os.environ,AVUL_REV='R1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    for k in ('PYTHONPATH','PYTHONOPTIMIZE'):env.pop(k,None)
    subprocess.run([sys.executable,'-B','-u',str(script),*map(str,args)],env=env,cwd=cwd,check=True)
def audits(out):
    # Hesap maliyeti eğitim panolarında ölçülür. Sınav sayımı sonucu değiştiremez.
    for prog,target,flags in [('yuk','cost',['--dogrula']),('denge','R1/strata',[]),('ornek','R1/ornek',[])]:
        name=out/'alt'/(target+'.json')
        with name.open('w') as fh:
            subprocess.run([sys.executable,'-B',str(out/'alt'/(prog+'.py')),*flags],stdout=fh,
                           cwd=out,env=dict(os.environ,AVUL_REV='R1'),check=True)
        if prog!='ornek' and read(name)!=read(HERE/'kayit'/name.name):
            raise ValueError('Ek denetim farkı '+target)
def prepare(out,trained=None):
    out.mkdir(parents=True,exist_ok=False)
    for name in ('0.004','0.005'):
        origin=HERE.parent/name
        check(origin)
        shutil.copytree(origin,out/'project/avul'/name,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('six','alt'):shutil.copytree(HERE/name,out/name,ignore=shutil.ignore_patterns('__pycache__'))
    if trained is None:
        # Tam REV10 tekrarını doğrudan aynı kaynak sürümünden üret.
        run(out,out/'project/avul/0.005/tekrar.py','--tam','--islem','4','--cikti',out/'clean')
    else:
        # Aynı REV10 çalışmasını yeniden kullanırken dosya ve seçim özetlerini kilide karşı doğrula.
        for name,h in read(HERE/'kayit/rev10.json').items():
            if sha(trained/name)!=h:raise ValueError('REV10 girdisi farklı '+name)
        shutil.copytree(trained,out/'clean',ignore=shutil.ignore_patterns('result','round','__pycache__'))
    run(out,out/'project/avul/0.005/src/iz.py',out/'clean')
    shutil.copyfile(out/'clean/base/old.npz',out/'six/old.npz')
def full(out,trained):
    import numpy as np
    if np.__version__!='2.3.5':raise ValueError('NumPy 2.3.5 gerekli')
    prepare(out,trained)
    run(out,out/'six/fit.py')
    for script in ('once','prepare','revlearn'):
        run(out,out/'alt'/(script+'.py'),*(['R1',6001679] if script=='revlearn' else []))
    root=out/'alt/R1'
    shutil.copyfile(HERE/'PLAN.md',root/'PLAN.md')
    run(out,out/'alt/exam.py',3350948600511)
    audits(out)
    for mode in ('count','karsisay','extra','uyku'):run(out,out/f'alt/{mode}.py')
    verify(out)
def verify(out):
    root=out/'alt/R1'
    for f in ('summary','scores'):
        if read(root/f'trial/{f}.json')!=read(HERE/f'kayit/{f}.json'):raise ValueError('Sayım farkı '+f)
    if read(root/'extra.json')!=read(HERE/'kayit/extra.json'):raise ValueError('Kontrol farkı')
    for name,h in read(HERE/'kayit/tekrar.json').items():
        if sha(root/name)!=h:raise ValueError('Eşleşmeyen dosya '+name)
    print('YENİ ÖLÇÜM • 84/84, beş koşul, tur ve karar özetleri EŞLEŞTİ')
if __name__=='__main__':
    if not __debug__:raise ValueError('Python -O kullanmayın')
    c=argparse.ArgumentParser(description=__doc__)
    mode=c.add_mutually_exclusive_group(required=True)
    for k in ('tam','hizli'):mode.add_argument('--'+k,action='store_true')
    c.add_argument('--cikti',type=Path,default=Path('avul006_sonuc'))
    c.add_argument('--rev10',type=Path,help='İsteğe bağlı, önceki tam REV10 çıktı dizini')
    args=c.parse_args()
    check(HERE)
    check(HERE.parent/'0.005')
    if args.hizli:run(HERE,HERE/'hizli.py')
    else:full(args.cikti.resolve(),args.rev10.resolve() if args.rev10 else None)
