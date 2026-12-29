"""Sınav dosyalarını kullanmadan ikiz üretimi ve nedensellik denetimi."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'kit'))
from ikiz import *
rng=np.random.default_rng(13843)
n=4096
seq,refs,t,common=world(317218,n)
i=np.arange(n)
a,b=refs.T//32
assert np.all(a!=b) and np.all(seq[0,i,t]//32==b)
for u in [0,1]:
    left,right=seq[:,i,t+u+1]//32
    ok=~common[:,u]
    assert np.array_equal(left==right,~ok)
    assert np.all(left[ok]==b[ok]) and np.all(right[ok]==a[ok])
    assert np.all(left[~ok]!=b[~ok]) and np.all(right[~ok]!=a[~ok])
for j in range(n):
    assert np.array_equal(seq[0,j,:t[j]+1],seq[1,j,:t[j]+1])
    for k in (0,1):
        styles=np.r_[seq[k,j,:t[j]+3],refs[j]]%32
        assert len(set(styles))==len(styles)
print('Çiftler',n,'aynı son',common[:,-1].sum(),'aynı iki',common.all(1).sum())
h=np.repeat(np.eye(16,32),32,axis=0).astype('f')
d,err=scores('son',[],h,(seq,refs,t,common),921,True)
for u in [0,1]:
    assert np.array_equal(d[0,:,1+u],(~common[:,u]).astype(float))
    assert np.array_equal(d[1,:,1+u],-(~common[:,u]).astype(float))
assert np.all(d[:,:,0]==1)
print('Birim vektörlerde önek ve doğru kol işareti',err)
obs=rng.normal(size=(15,24,32)).astype('f')
x=rng.normal(size=(32,17,32)).astype('f')
for name in ['bag','iz','geri','guven','ozgur','son','cogunluk','hareketli',*sys.argv[1:]]:
    p=import_module(name).fit(x,9327) if name not in BASE else []
    digests=list(map(digest,p))
    y=readout(name,p,obs)
    assert np.array_equal(y,readout(name,p,obs))
    q=rng.permutation(len(obs))
    dif=[np.abs(y[q]-readout(name,p,obs[q])).max()]
    for m in range(1,25):
        z=readout(name,p,obs[:,:m].copy())
        dif.append(np.abs(y[:,:m]-z).max())
    for j in range(len(obs)):
        dif.append(np.abs(y[j]-readout(name,p,obs[j:j+1].copy())[0]).max())
    assert max(dif)<1.e-5
    assert digests==list(map(digest,p))
    print(name,'en büyük fark',float(max(dif)))
