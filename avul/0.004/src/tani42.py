"""Tanı girdileri öğrenciye çıkış geri bildirimi vermez."""
from ad42 import *
import akis42,tek42,gate42,review42
def eski_bank(p,k):
    z=np.stack([temsil.single(11,p,x[:,:(1000,1064)[m]],m) for m,x in enumerate(f(k))])
    return z.reshape(2,12,-1,z.shape[-1])
def ilk_model(i,k,seed):
    p=oku(eski/('kilit/p%02d.npz'%i));q=oku(eski/('kilit/q%02d.npz'%i))
    return eval10(eski_bank(p,k),eski_bank(p,k+1),q,'mlp',seed)
def yan(v,b,q,m,seed):
    a={};g=[]
    def puan(x,c,t):return ortam.score(ogren42.predict(q,x,m),c,t)
    for i in range(3,11):
        x,c,t,ex=ortam.test(v,i,seed+i)
        for name,r in ex.items():a[name+str(i)]=puan(r,c,t)
        for l in (0,1,2):
            z=x.copy();z[:,:15-3*l]=0
            a['uz%d_%d'%(l,i)]=puan(z,c,t)
        z=x.copy();z[:,-2:]=0
        a['sorusuz'+str(i)]=puan(z,c,t)
        z=x.copy();z[:,:-2]=x[np.arange(len(x))^1,:-2]
        a['ters'+str(i)]=puan(z,c,t)
        a['sabit'+str(i)]=puan(*ortam.test(b,i,seed+i)[:3])
        if m=='gate':g.append(gate42.weights(q,x).mean(0))
    a['tek_sakli']=puan(*tek42.gen(v,seed+7))
    if g:a['kapi']=np.stack(g)
    streams,c,keya,keyb=akis42.gen(v,seed+13)
    for name,x in streams.items():
        for length in range(2,6):
            key=keyb if name=='switch' else keya
            a[name+str(length)]=puan(akis42.prefix(x,length),c,key)
    assert (a['switch3'][:,1]==a['pulse3'][:,1]).all()
    assert (a['switch3'][:,0]!=a['pulse3'][:,0]).all()
    return a
def durum(d,k):
    first=d['ilk'+str(k)];main=d['ana'][:,k-1]
    assert np.array_equal(first[...,0],main[...,0])
    x=dogru(first);y=dogru(main)
    eski=first[...,1]==first[:,np.arange(256)^1,0]
    return dict(ilk_eski_dogru=eski.sum(),yeniye_gecen=(eski&y).sum(),ilk_yanlis=(~x).sum(),duzelen=(~x&y).sum(),ilk_dogru=x.sum(),bozulan=(x&~y).sum(),son=100*y.mean(),temiz=100*dogru(d['temiz'+str(k)]).mean())
def fark(a,b):
    x=dogru(a);y=dogru(b)
    assert np.array_equal(a[...,0],b[...,0])
    return dict(once=100*x.mean(),sonra=100*y.mean(),duzelen=(~x&y).sum(),bozulan=(x&~y).sum(),adet=x.size)
def aki(d):return {s:[100*dogru(d[s+str(i)]).mean() for i in range(2,6)] for s in ('stable','pulse','switch')}
def sor(d):
    return {s:[100*dogru(d[s+str(k)]).mean() for k in range(3,11)] for s in ('uz0_','uz1_','uz2_','sorusuz','ters','sabit')}
def pass2(v,b,q,seed):
    y=eval10(v,b,q,'review',seed,alt=lambda x:review42.first(q,x))
    z=eval10(v,b,q,'review',seed)
    return y,z
