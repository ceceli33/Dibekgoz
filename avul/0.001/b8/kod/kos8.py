"""REV8'in görsel okuma, aktarım ve seçici bileşenlerini yeniden öğren."""
from banka8 import np,prev,ROOT,HERE,o
from pathlib import Path
import hashlib
import algila8,goz8,aktar8,deneyim8,sec8

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify():
    if not __debug__:raise RuntimeError('Python denetimleri gerekli.')
    for line in (HERE/'ORTA.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert sha(ROOT/name)==digest,name

def models(i):return (algila8.Algila(24200000+i),aktar8.Aktar(24220000+i),sec8.Sec(24240080+i))
def arrays(trio):return [w for model in trio for w in model.weights()]
def restore(i,dst):
    trio=models(i)
    with np.load(dst/f'{i:02}.npz',allow_pickle=False) as f:
        for j,a in enumerate(arrays(trio)):
            a[...]=f[str(j)]
            assert np.isfinite(a).all()
            a.setflags(write=False)
    return trio
def train(i,dst):
    h=o.prepare(i,False)[2]
    h.setflags(write=False)
    A,M,S=models(i)
    A.fit(h[goz8.film(np.random.default_rng(24210000+i),49152,1024)])
    M.fit(h,i)
    S.fit(*deneyim8.training(i,h))
    ws=arrays((A,M,S))
    assert all(np.isfinite(a).all() for a in ws)
    # Algıdaki sabit rastgele izdüşüm başlangıç tohumundan birebir gelir.
    assert np.array_equal(A.proj,models(i)[0].proj)
    np.savez_compressed(dst/f'{i:02}.npz',**{str(j):w for j,w in enumerate(ws)})
