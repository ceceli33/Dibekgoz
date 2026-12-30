from ana42 import *
import kcca42
from concurrent.futures import ProcessPoolExecutor
# yöntem, boyut, düzenleme, ikinci aşama
konf=[('ilk',2,.2,'raw'),('cca',1,.15,'raw'),('cca',2,.15,'raw'),('cca',1,.015,'raw'),('cca',2,.015,'raw'),('cca',1,.003,'cdf'),('cca',1,.06,'cdf'),('k',1,.01,'raw'),('k',2,.02,'raw'),('k',1,.08,'cdf')]
@lru_cache(maxsize=4)
def f(k):
    a=oku('ara/f%d.npz'%k)
    return a['x'],a['y']
def tur(p,x,m):
    return (x-p['mu%d'%m])@p['w%d'%m]
def fit(j,shuffle=False):
    a,d,reg,post=konf[j]
    r=np.random.default_rng(4444);x,y=f(0)
    order=r.permutation(len(x))
    x=x[order];y=y[r.permutation(order) if shuffle else order]
    if a=='ilk':x=x[:,:1000];y=y[:,:1064]
    if a=='k':p=kcca42.fit(x,y,d,reg,123)
    else:p=cca4.fit(x,y,d,reg)
    for m,v in enumerate([x,y]):
        z=kcca42.transform(p,v,m) if a=='k' else tur(p,v,m)
        p[f'ecdf{m}']=np.sort(z,axis=0)
    return p
def don(j,p,v,m):
    a,d,reg,post=konf[j]
    if a=='ilk':v=v[:,:(1000,1064)[m]]
    z=kcca42.transform(p,v,m) if a=='k' else tur(p,v,m)
    if post=='cdf':
        ref=p[f'ecdf{m}']
        z=np.column_stack([np.interp(u,b,np.linspace(-1.4,1.4,len(b))) for u,b in zip(z.T,ref.T)])
    z=np.c_[z,np.ones(len(z))]
    return (z/np.linalg.norm(z,axis=1,keepdims=True)).astype('f')
def code(j,p,k):
    z=np.stack([don(j,p,v,m) for m,v in enumerate(f(k))])
    return z.reshape(2,12,-1,z.shape[-1])
def olc(b):
    out=[]
    for m in (0,1):
        x,c,t=ortam.match(b,m,415070+m,n=4096)
        out.append(oran(ortam.score(x,c,t)))
    return np.array(out)
def test(j):
    p=fit(j)
    np.savez('ara/p%d.npz'%j,**p)
    return np.r_[olc(code(j,p,1)),olc(code(j,p,2))]
def sirala():
    return sorted(range(10),key=lambda j:(min(val(6+j)['puan']),np.mean(val(6+j)['puan']),-j),reverse=True)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        for j,s in enumerate(pool.map(test,range(10))):
            rec(j+6,'Ortak temsil. Serbest görsel, ses ve sabit görsel, ses',ayar=konf[j],puan=s)
            print(s.round(2))
    print(sirala())
