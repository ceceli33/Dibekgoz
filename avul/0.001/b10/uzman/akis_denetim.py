"""Bağımsız, yalnız yapay veriye dayanan REV10 zaman ve puanlama kontrolleri."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'kod'),
                str(Path(__file__).resolve().parents[2] / 'b9' / 'kod')]
import numpy as np
import akis10 as net


def check():
    r = np.random.default_rng(32574)
    def fake(shape):
        return (r.normal(size=shape) * .15).astype('f')
    p = []
    for _ in range(3):
        p.extend([np.zeros(32,'f'),np.ones(32,'f'),fake((32,32)),fake(32),
                  fake((32,16)),fake(16),fake((16,4)),fake(4)])
    obs = fake((27,26,32))
    arms,weights = net.infer(p,obs)
    for i in range(2,26):
        z = obs.copy()
        z[:,i:] = fake(z[:,i:].shape)
        short, pay = net.infer(p,z)
        assert np.array_equal(arms[:,:i-1],short[:,:i-1])
        for full,changed in zip(weights,pay):
            assert np.array_equal(full[:,:i-1],changed[:,:i-1])
    arms2,weights2 = net.infer(p,obs[::-1])
    np.testing.assert_allclose(arms, arms2[::-1], atol=1e-6)
    for a,b in zip(weights,weights2):
        np.testing.assert_allclose(a, b[::-1], atol=1e-6)
    # Eşitliğin yarım sayıldığını doğrudan tüm ikilileri sayarak sınar.
    x,y = [r.integers(5,size=n) for n in (531,425)]
    d = x[:,None]-y
    expect = np.mean((d>0) + .5*(d==0))
    assert abs(net.auc(x,y)-expect)<1e-12
    # Gerçek çizim havuzu yerine rastgele tablo ve öğrenilmemiş ağırlıklar.
    h = fake((512,32))
    scores = net.exam(p,h,12751)
    obs,change,bad,_ = net.world(np.random.default_rng(12751),h,640,False)
    target = obs/np.linalg.norm(obs,axis=-1,keepdims=True)
    independent = []
    n1=n0=0
    for i in range(5,25):
        arms,(a,b,c) = net.infer(p,obs[:,:i+1])
        values=[]
        for v in (a,b,c,a[np.arange(640)-1]):
            pred=np.einsum('bk,bkd->bd',v[:,-1],arms[:,-1])
            pred/=np.linalg.norm(pred,axis=1,keepdims=True)
            values.append(np.einsum('bd,bd->b',pred,target[:,i+1]).mean(dtype='d'))
        independent.append(values)
        n1+=np.count_nonzero(change[:,i]&~bad[:,i])
        n0+=np.count_nonzero(~change[:,i]&bad[:,i])
    assert [n1,n0]==[scores['n1'],scores['n0']]
    delta=np.abs(np.mean(independent,axis=0)-[scores[k] for k in ('uyar','izsiz','sabit','kaydir')])
    assert delta.max()<1e-6
    print('24 gelecek değişimi, akış sırası, AUC eşitliği ve 4 ölçüm geçti. En büyük fark',delta.max())


if __name__=='__main__':
    check()
