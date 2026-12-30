"""Aynı anda yaşanan görüntü ve sesten ortak etkinlik öğren."""
from kayit import *
import ortam,cca4,bag4
ayar=[('cca',2,.1),('cca',8,1.),('cca',4,10.),('egr',1,1.),('egr',2,1.),('bag',2,400),('bag',8,400),('bag',16,800),('egr',1,1.),('bag',8,400)]
ayar.extend([("egr",1,.15),("egr",2,.2),("cca",2,.1),("egr",1,2.),("cca",2,3.)])
def etkinlik(j,k):
    if j<10:return bank(k)
    import yeni
    return yeni.oku(k)
def fit(j,seed,shuffle=False):
    a,d,r=ayar[j];b=etkinlik(j,0);g=np.random.default_rng(seed)
    i=g.permutation(len(b['x']));x=b['x'][i];y=b['y'][g.permutation(i) if shuffle else i]
    return bag4.fit(x,y,d,seed,r) if a=='bag' else cca4.fit(x,y,d,r)
def single(j,p,x,m):
    a=ayar[j][0]
    if a=='bag':return bag4.transform(p,x,m)
    if a=='cca':return cca4.transform(p,x,m)
    z=(x-p[f'mu{m}'])@p[f'w{m}']
    z=np.c_[z,np.ones(len(z))]
    return (z/np.linalg.norm(z,axis=1,keepdims=True)).astype('f')
def code(j,p,k):
    b=etkinlik(j,k)
    z=np.stack([single(j,p,b[c],m) for m,c in enumerate('xy')])
    return z.reshape(2,12,-1,z.shape[-1])
def hiz(j):
    p=fit(j,5300,shuffle=j>=8)
    np.savez('agirlik/deneme%d.npz'%j,**p)
    r=[]
    for k in (1,2):
        b=code(j,p,k)
        w=[]
        for m in (0,1):
            o,c,t=ortam.match(b,m,8714+m,2048)
            h=ortam.score(o,c,t); w.append((h[:,0]==h[:,1]).mean()*100)
        x,y=b.reshape(2,-1,b.shape[-1])
        w.extend([(x*y).sum(1).mean(),(x*np.random.default_rng(99).permutation(y)).sum(1).mean()])
        r.append(w)
    return np.array(r)
if __name__=='__main__':
    for j in range(10):
        r=hiz(j);print(j,r.round(3),flush=True)
        rec(11+j,'Duyusal eşleme '+str(ayar[j]),esler_karisik=j>=8,serbest_sabit_gor_ses_kos_karisik=r)
