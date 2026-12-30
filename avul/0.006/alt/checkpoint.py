from env import *
import iz,secrets
from fit import signature
from concurrent.futures import ProcessPoolExecutor
R=D/os.environ.get('AVUL_REV','R1')
Q=R/'trial'
def chain():
    prev=None;last=None
    for t in range(1,101):
        path=R/f'steps/{t:03}.json'
        d=p.read(path)
        assert prev==d['onceki'] and d['tur']==t and d['sayi']==5376 and d['ayrisan']>0
        a,b=d['ilk_ve_son']
        if last is not None:assert last==a
        else:assert a==[signature(p.load(R/f'steps/init_{k}.npz')) for k in 'gh']
        assert all(i!=j for i,j in zip(a,b))
        last=b;prev=p.sha(path)
    assert last==[signature(p.load(R/f'steps/{k}.npz')) for k in 'gh']
    return prev
def files():
    paths=[D/k for k in ('env.py','neuron.py','revlearn.py','prepare.py','checkpoint.py','exam.py','count.py','old.npz')]
    paths+=[R/'PLAN.md',R/'experience.json']
    for name in ('steps','control'):paths+=list((R/name).glob('*'))
    for name in ('base.py','fit.py','mind.py','deep.py'):paths.append(HOME/'six'/name)
    for item in ('0.005/src','0.004/src','0.004/taban'):paths.extend((HOME/'project/avul'/item).glob('*.py'))
    for folder in ('models','weights'):paths+=list((p.OUT/folder).glob('*'))
    paths+=list((p.OUT/'learn').glob('*.json'))+[p.OUT/'base/train.npy',p.OUT/'base/old.npz']
    paths+=list((HOME/'six/weights').glob('*.npz'))
    return {str(f.relative_to(HOME)):p.sha(f) for f in paths}
def lock():
    assert (iz.verify(p.OUT) and not set(p.world.TRAIN)&set(p.world.SEALED) and len(p.world.SEALED)==6)
    assert p.world.BARS.tolist()==[90,85,80,80,80,80,85,80,80,75]
    p.legacy._check(p.load(D/'old.npz'),None)
    Q.mkdir()
    p.save(Q/'lock.json',dict(last=chain(),files=files(),jobs=p.JOBS))
    print('Kilit',p.sha(Q/'lock.json'),flush=True)
def confirm():
    d=p.read(Q/'lock.json')
    assert d['files']==files() and p.JOBS==d['jobs'] and d['last']==chain()
    if (Q/'seed.json').exists():assert p.read(Q/'seed.json')['lock']==p.sha(Q/'lock.json')
    if (Q/'banks.json').exists():assert all(p.sha(Q/n)==v for n,v in p.read(Q/'banks.json').items())
def makebank(k):p.senses.make(k,Q)
def banks(seed=None):
    confirm()
    seed=seed if seed is not None else 3100000000000+secrets.randbelow(300000000000)
    p.save(Q/'seed.json',dict(seed=seed,lock=p.sha(Q/'lock.json')))
    start=1701+(int(R.name[1:])-1)*10
    with ProcessPoolExecutor(4) as ex:list(ex.map(makebank,range(start,start+4)))
    seen=[set(),set()]
    for folder in (p.OUT/'base/tam1/rev2/veri',p.OUT/'new',HOME/'six/trial',HOME/'six/probe',Q):
        for path in sorted(folder.glob('b*.npz')):
            b=p.load(path)
            for j,key in enumerate('va'):
                v=b[key]
                assert v.dtype==np.uint8 and v.shape[1:]==((33,28) if j else (85,28))
                assert np.all((v[:,:,:12] if j else v[:,:,12:])==136)
                h=[p.digest(a) for a in v]
                if folder==Q:assert not seen[j].intersection(h) and len(set(h))==len(h)
                seen[j].update(h)
    print('Benzersiz duyu',list(map(len,seen)),flush=True)
    p.save(Q/'banks.json',{f.name:p.sha(f) for f in Q.glob('*.*') if f.suffix in ('.npz','.npy')})
