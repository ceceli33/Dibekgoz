"""Öğrenci yalnız geçmiş gözlemlerle çalışır. Öğretmen, anahtar veya görev kodu yok."""
import numpy as np
from compose import forward,back,dist,layer,project
from relay import warp,soften,predict
from redundant import redundancy

def prepare(p,x):
    m=np.any(x!=0,-1)
    z=project(x,False)
    return warp(soften(z,p['knots'],p['shrink']),p['curve'])[0],m

def match(p,u,m):
    out,_=forward(p,u[:,:,:3])
    delta=out-u[:,:,3,None]
    err=2*np.log1p((delta/p['scale'])**2/3)
    return (err*m[:,:,None]).sum(1)
def hidden(x,seed):
    r=np.random.default_rng(seed); n=len(x)
    i=(r.random(x.shape[:2])+np.any(x!=0,-1)).argmax(1)
    visible=x.copy()
    y=visible[np.arange(n),i,:].copy()
    visible[np.arange(n),i]=0
    return visible,y[:,:6].copy(),y[:,6:].copy()
def check(p,s):
    x,q,y=s
    pred=predict(p,x,q)
    return np.log1p(((pred-y)**2).sum(1)/float(p['scale'])**2)
def coverage(p,u,m):
    energy=match(p,u,m)
    e=energy.min(1)/m.sum(1)
    return e

def trials(p,u,m,rng,n):
    # Rastgele öneriler. Son hücre için, en az bir örnekte daha iyi uyum değil,
    # pano boyunca tutarlı kalan tek bir işlem yolu aranır.
    width,k=p['out'].shape
    W=rng.normal(0,1.1/np.sqrt(width),(width,n)).astype('f')
    W*=rng.uniform(.4,2.8,(1,n)).astype('f')
    if n==1:return W
    base=match(p,u,m).min(1)
    _,(_,cache)=forward(p,u[:,:,:3])
    hidden=cache[-1]
    gain=[]
    for i in range(0,n,32):
        v=hidden@W[:,i:i+32]
        v=v.reshape(len(u),u.shape[1],3*k,-1)
        d=(v-u[:,:,3,None,None])/p['scale']
        cost=(2*np.log1p(d*d/3)*m[:,:,None,None]).sum(1).min(1)
        gain.extend(np.maximum(0,base[:,None]-cost).mean(0))
    return W[:,[np.argmax(gain)]]

def append(p,w):
    return dict(p,out=np.column_stack((p['out'],w)),offset=np.r_[p['offset'],np.zeros(1,'f')])
def erase(p,j):
    return dict(p,out=np.delete(p['out'],j,1),offset=np.delete(p['offset'],j))
def practice(p,u,m,rng,steps):
    # Eski sütunlar ve ortak katman salt okunur. İki aşamada yalnız deneme sütunu.
    k=p['out'].shape[1]
    mom=0.;var=0.
    for t in range(1,steps+1):
        ids=rng.integers(len(u),size=32)
        z,(c1,c2)=forward(p,u[ids,:,:3])
        prob,delta=dist(z,u[ids,:,3],m[ids],p['scale']*(1+max(0.,1-2*t/steps)),True)
        g,dx=back(p,c2,(delta*prob[:,None,:]/32).reshape(-1,k))
        f,_=back(p,c1,dx[:,0].reshape(-1,k))
        v=np.r_[g['out'][:,-1]+f['out'][:,-1],g['offset'][-1]+f['offset'][-1]]
        mom=.9*mom+.1*v;var=.999*var+.001*v*v
        jump=.009*min(1.,.08+2*(1-t/steps))*np.sqrt(1-.999**t)/(1-.9**t)*mom/(np.sqrt(var)+1e-8)
        p['out'][:,-1]-=jump[:-1]
        p['offset'][-1]-=.12*jump[-1]
    return p

def run(p,x,seed,n=128,cycles=2,swap=True,steps=360):
    # 4096 pano öneri üretimi, 2048 iç seçim, son 2048 geri alma denetimi.
    assert x.shape==(8192,5,8)
    rng=np.random.default_rng(seed)
    u,m=prepare(p,x[:4096])
    panel=hidden(x[4096:6144],seed+1)
    fence=hidden(x[6144:],seed+2)
    frozen=p; pre=check(p,panel)
    history=[]
    for j in range(cycles):
        energy=coverage(p,u,m)
        vals=u[:,:,:3][m].ravel()
        near=redundancy(p,vals)
        item=dict(oz_kayip=float(pre.mean()),uyumsuzluk=float(energy.mean()),mesafe=near,hucresayisi=len(near))
        history.append(item)
        if energy.mean()<=.54 and pre.mean()<=.85:
            item['karar']='yeterli';break
        # Kısmen zor panolar, kısmen tüm panolar.
        ids=np.argsort(-energy)[:1024]
        sample=ids[rng.choice(len(ids),256,replace=False)]
        w=trials(p,u[sample],m[sample],rng,n)
        pool=np.r_[np.arange(len(m)),np.tile(ids,3)]
        prospect=practice(append(p,w),u[pool],m[pool],rng,steps)
        options=[('ekle',-1,prospect)]
        if swap and near.min()<.08:
            for idx in np.argsort(near)[:2]:
                if near[idx]<.08:options.append(('yenile',int(idx),erase(prospect,idx)))
        records=[]; menu=[]
        for label,idx,alt in options:
            post=check(alt,panel);diff=pre-post
            margin=float(diff.mean()-1.64*diff.std()/np.sqrt(len(pre)))
            records.append(dict(islem=label,sira=idx,kayip=float(post.mean()),marj=margin))
            # Az yer kaplayan değişime küçük öncelik. Yararsız değişim yine reddedilir.
            if margin>.003:menu.append((margin+.005*(label=='yenile'),label,idx,alt,post))
        item['deneme']=records
        if not menu:
            item['karar']='reddet';break
        _,label,idx,p,pre=max(menu,key=lambda z:z[0])
        item.update(karar=label,sira=idx)
    before=check(frozen,fence);after=check(p,fence)
    delta=before-after
    accept=bool(delta.mean()>1.64*delta.std()/np.sqrt(len(delta))+.001)
    changed=bool(p is not frozen)
    if not accept:p=frozen
    return p,dict(adim=history,once=float(before.mean()),deneme_sonra=float(after.mean()),
                  sonra=float(after.mean() if accept else before.mean()),degisim=accept,geri=changed and not accept,
                  eski_hucre=len(frozen['offset']),yeni_hucre=len(p['offset']))
