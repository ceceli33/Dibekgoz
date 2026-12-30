"""AVUL 0.007 CPU. Seçim, korunma ve ek matematik sınaması."""
import sys,os,shutil,subprocess,json,hashlib,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(root):
    for line in (root/'MANIFEST.sha256').read_text().splitlines():
        h,k=line.split('  ',1)
        f=root/k
        if not f.resolve().is_relative_to(root) or f.is_symlink() or sha(f)!=h:raise ValueError(k)
def run(dst,prog,*args):
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
    for k in ('AVUL_REV','PYTHONPATH','PYTHONOPTIMIZE'):env.pop(k,None)
    subprocess.run([sys.executable,'-Bu',str(prog),*map(str,args)],check=True,cwd=dst,env=env)
def train(out,base):
    import numpy as np
    if np.__version__!='2.3.5':raise ValueError('numpy==2.3.5')
    for name in ('0.004','0.005','0.006'):check(HERE.parent/name)
    if base is None:
        run(HERE,HERE.parent/'0.006/tekrar.py','--tam','--cikti',out)
    else:
        out.mkdir(exist_ok=False,parents=True)
        for name in ('project','clean','six','alt'):(out/name).symlink_to(base/name,target_is_directory=True)
    root=out/'seven'
    shutil.copytree(HERE/'src',root)
    for f in ['PLAN.md','MATH.md']:shutil.copyfile(HERE/f,root/f)
    for s in ('design7','read7','maketwo','develop2'):run(out,root/(s+'.py'))
    d=root/'R2'
    (root/'prep_two').rename(d)
    for name in ('ear','ridge0','ridge1','blend'):shutil.copyfile(root/f'aux2/{name}.npz',d/f'{name}.npz')
    shutil.copyfile(HERE/'METHOD.md',d/'METHOD.md')
    run(out,root/'trial2.py',2,7043442019874)
    run(out,root/'recount.py',2)
    run(out,root/'math7.py',8432674509012)
def verify(out):
    root=out/'seven'
    d=root/'R2'
    for f in ('scores','summary'):
        if read(d/(f+'.json'))!=read(HERE/f'kayit/{f}.json'):raise ValueError(f)
    if read(root/'transfer/results.json')!=read(HERE/'kayit/results.json'):raise ValueError('matematik')
    for k,h in read(HERE/'kayit/tekrar.json').items():
        if sha(root/k)!=h:raise ValueError('Özet farklı '+k)
    live=read(d/'live.json')['all']
    assert live['ek6']==2*live['ek7'] and live['satir']==430080
    print('0.007 • 100 tur, ana sınav, uzman çağrıları ve dört girdi deneyi eşleşti')
if __name__=='__main__':
    if not __debug__ or sys.version_info<(3,11):raise RuntimeError('Python 3.11+ ve açık denetimler gerekli')
    c=argparse.ArgumentParser(description=__doc__)
    flags=c.add_mutually_exclusive_group(required=True)
    flags.add_argument('--tam',action='store_true');flags.add_argument('--hizli',action='store_true')
    c.add_argument('--rev6',type=Path,help='Aynı depodan üretilmiş doğrulanmış 0.006 tam çıktı dizini')
    c.add_argument('--cikti',type=Path,default=Path('avul007'))
    args=c.parse_args()
    check(HERE)
    if args.hizli:run(HERE,HERE/'hizli.py')
    else:
        out=args.cikti.resolve()
        train(out,args.rev6.resolve() if args.rev6 else None)
        verify(out)
