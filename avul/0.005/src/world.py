"""Yalnız üretici. Simgeler, miktarlar ve seçenekler öğrenciye aktarılmaz."""
from functools import lru_cache
import numpy as np
from itertools import product

OPS=(np.add, lambda a,b:np.abs(a-b), np.minimum, np.maximum)
HIDDEN=((1,0),(0,1))
DEV=((2,3),(3,2))
BARS=np.array([90,85,80,80,80,80,85,80,80,75])
T=np.array(list(product(range(1,13), repeat=3)))
SIG=np.sort(T,axis=1)@np.array([1,13,169])
def rule(op1,op2,k):
    return OPS[op2](OPS[op1](T[:,(k+1)%3],T[:,(k+2)%3]), T[:,k])

def family():
    vals=[]; names=[]; ids={}
    for u,v,k in product(range(4),range(4),range(3)):
        col=rule(u,v,k)
        i=next((i for i,z in enumerate(vals) if np.array_equal(z,col)),len(vals))
        if i==len(vals):
            vals.append(col); names.append((u,v,k))
        ids[u,v,k]=i
    return np.stack(vals,1),names,ids
F,NAMES,ID=family()
VALID=(F>0)&(F<=12)
def group(g):return np.unique([i for (u,v,k),i in ID.items() if (u,v) in g])
SEALED=group(HIDDEN); VALIDATE=group(DEV)
TRAIN=np.setdiff1d(np.arange(F.shape[1]),np.r_[SEALED,VALIDATE])
def pick(r,values,n):return values[r.integers(len(values),size=n)]

def sample(bank,m,amt,j): return bank[m,amt-1,j]

def training(bank,seed,n=49152,noise=.18):
    """Sonraki gözlem, tek duyulu panolar, değişken sayıda örnek."""
    r=np.random.default_rng(seed)
    rules=pick(r,TRAIN,n)
    ids=np.empty((n,6),int)
    for code in TRAIN:
        idx=np.flatnonzero(rules==code)
        a=np.flatnonzero(VALID[:,code])
        rows=pick(r,a,(len(idx),6))
        while True:
            dup=(np.diff(np.sort(SIG[rows],axis=1),axis=1)==0).any(1)
            if not dup.any():break
            rows[dup]=pick(r,a,(dup.sum(),6))
        ids[idx]=rows
    result=F[ids,rules[:,None]].copy()
    # Kimi eğitim bölümlerinde rastgele bir gözlem aykırıdır.
    length=r.integers(3,6,n)
    loc=np.flatnonzero(r.random(n)<noise)
    pos=5-length[loc]+(r.random(len(loc))*length[loc]).astype(int)
    result[loc,pos]=(result[loc,pos]+r.integers(1,12,len(loc))-1)%12+1
    vals=np.concatenate([T[ids],result[...,None]],axis=-1)
    obs=sample(bank,r.integers(2,size=(n,1,1)),vals,r.integers(bank.shape[2],size=vals.shape))
    obs[:,:5]*=(np.arange(5)>=5-length[:,None])[...,None,None]
    return obs[:,:5].reshape(n,5,8).copy(),obs[:,5,:3].reshape(n,6).copy(),obs[:,5,3].copy()

def pairs(field,final):
    if field==11: spec=((0,0),(1,1))
    elif field==12: spec=((2,0),(3,1))
    else: spec=HIDDEN if final else DEV
    return [(ID[*spec[0],i],ID[*spec[1],j]) for i in range(3) for j in range(3)]

def verify_examples(ids,shown,code,margin=0,final=False):
    cost=(F[ids]!=shown[...,None]).sum(1)
    if not final:cost[:,SEALED]=99
    return ((cost[:,code]<=margin)&((cost<=margin).sum(1)==1))

def core(r,n,field,final):
    """Örneklerden tek çözüm. Yanlış ilk satır varsa en çok bir hata toleransı."""
    L=5 if field<=13 else 3
    lure=field in (19,20)
    s=L+int(lure)
    pp=pairs(field,final)
    ps=r.integers(len(pp),size=n)
    triple=np.zeros((n,s+1,3),int)
    out=np.zeros((n,2,s+1),int)
    for p,(a,b) in enumerate(pp):
        idx=np.flatnonzero(ps==p)
        if not len(idx):continue
        ok=VALID[:,a]&VALID[:,b]
        pool=np.flatnonzero(ok)
        qs=np.flatnonzero(ok&(F[:,a]!=F[:,b]))
        assert len(qs)
        for _ in range(100):
            cnt=max(len(idx)*3,24)
            ids=pick(r,pool,(cnt,s+1))
            ids[:,-1]=pick(r,qs,cnt)
            if lure:ids[:,0]=pick(r,qs,cnt)
            res=F[ids][:,:,[a,b]].transpose(0,2,1).copy()
            if lure:res[:,:,0]=res[:,::-1,0].copy()
            keep=(np.diff(np.sort(SIG[ids],axis=1),axis=1)>0).all(1)
            for j,code in enumerate((a,b)):
                keep &= verify_examples(ids[:,:-1],res[:,j,:-1],code,int(lure),final)
                if lure:keep &=verify_examples(ids[:,1:-1],res[:,j,1:-1],code,final=final)
            right=np.flatnonzero(keep)[:len(idx)]
            take=idx[:len(right)]
            triple[take]=T[ids[right]];out[take]=res[right]
            idx=idx[len(right):]
            if not len(idx):break
        if len(idx):raise RuntimeError(('Örnekler tekil değil',field,p,a,b,len(idx)))
    return triple,out

def _decoy_pairs(bank,seed,src,query,ids,s):
    """İlk altı panoya iki eğitim çifti. Hedef yanıtı ve ipucu kullanılmaz."""
    r=np.random.default_rng([seed,53])
    h=len(src); n=2*h
    lure=int(s==4)
    # İki çeldirici kural da aynı sorguda geçerli ve birbirinden farklı yanıt verir.
    q=np.repeat((query-1)@np.array([144,12,1]),2)
    known=F[:,np.r_[TRAIN,VALIDATE]]
    train=known[:,:len(TRAIN)]
    triples=np.empty((n,s,3),int)
    results=np.empty((n,2,s),int)
    pending=np.arange(n)
    for _ in range(100):
        if not len(pending):break
        rows=r.integers(len(T),size=(len(pending),s))
        qs=q[pending]
        x=train[rows]; y=train[qs]
        ok=((x>0)&(x<=12)).all(1)&(y>0)&(y<=12)
        i=np.arange(len(rows))
        a=(r.random(ok.shape)+ok).argmax(1)
        ok &= y!=y[i,a,None]
        if lure:ok &= x[:,0]!=x[i,0,a,None]
        b=(r.random(ok.shape)+ok).argmax(1)
        shown=np.stack((x[i,:,a],x[i,:,b]),axis=1)
        if lure:shown[:,:,0]=shown[:,::-1,0].copy()
        sig=np.sort(np.c_[SIG[rows],SIG[qs]],axis=1)
        keep=ok.any(1)&(np.diff(sig,axis=1)>0).all(1)
        # Her iki pano da açık aileler içinde temiz satırlardan tekil çözülebilir.
        for j in range(2):
            miss=known[rows]!=shown[:,j,:,None]
            keep &= (miss.sum(1)<=lure).sum(1)==1
            if lure:keep &= (~miss[:,1:].any(1)).sum(1)==1
        triples[pending[keep]]=T[rows[keep]]
        results[pending[keep]]=shown[keep]
        pending=pending[~keep]
    if len(pending):raise RuntimeError(('Çeldirici çift üretilemedi',s,len(pending)))
    # Hedef gibi her çift aynı duyusal girdileri ve kayıt dizinlerini paylaşır.
    pool=np.repeat(np.c_[ids[:,:20],ids[:,27:]],2,axis=0)
    ix=np.take_along_axis(pool,r.random(pool.shape).argsort(1)[:,:4*s],axis=1)
    vals=np.concatenate((np.repeat(triples[:,None],2,axis=1),results[...,None]),-1)
    raw=sample(bank,np.repeat(src,2)[:,None,None,None],vals,ix.reshape(n,1,s,4))
    xx=np.zeros((h,4,5,8),'f'); xx[:,:,-s:]=raw.reshape(h,4,s,8)
    qq=sample(bank,src[:,None,None],r.integers(1,13,(h,4,3)),
              r.integers(bank.shape[2],size=(h,4,3))).reshape(h,4,6)
    return xx,qq

def test(bank,field,seed,n=256,final=False):
    if n%2 or not 11<=field<=20: raise ValueError()
    r=np.random.default_rng(seed); h=n//2
    triples,res=core(r,h,field,final)
    s=triples.shape[1]-1
    src=r.integers(2,size=h)
    if field==15:src[:]=0
    if field==16:src[:]=1
    dst=src if field<=14 else 1-src
    # Tek bölümde duyusal kayıtlar farklıdır. İkizler aynı konumları paylaşır.
    ids=r.random((h,bank.shape[2])).argsort(1)
    vals=np.concatenate((np.repeat(triples[:,None,:-1],2,axis=1),res[:,:,:-1,None]),-1)
    raw=sample(bank,src[:,None,None,None],vals,ids[:,:4*s].reshape(h,1,s,4))
    x=np.zeros((h,2,5,8),'f');x[:,:,-s:]=raw.reshape(h,2,s,8)
    q=sample(bank,dst[:,None],triples[:,-1],ids[:,20:23]).reshape(h,6)
    cor=res[:,:,-1]
    used=(cor[:,:,None]==np.arange(1,13)).any(1)
    foil=(r.random((h,12))+2*used).argsort(1)[:,:2]+1
    opts=np.take_along_axis(np.c_[cor,foil],r.random((h,4)).argsort(1),axis=1)
    key=(opts[:,None,:]==cor[:,:,None]).argmax(2)
    choices=sample(bank,dst[:,None],opts,ids[:,23:27])
    assert np.all(key[:,0]!=key[:,1])
    length={17:2,18:38,20:38}.get(field,1)
    if length==1:
        hist=x.reshape(n,1,5,8)
        cues=np.zeros((n,1,8),'f'); cue=np.zeros((n,8),'f')
        taskq=np.repeat(q,2,axis=0)[:,None,:]
    else:
        # En az 32 sonraki gerçek pano. Hedefler ilk altı arasında rastgele konumlu.
        # Aynı gözlenebilir geçmişi taşıyan iki sorgunun ipuçları farklıdır.
        pre=length-32 if length>2 else 2
        prefix=r.random((h,pre)).argsort(1)
        positions=prefix[:,:2]
        mask=np.ones((h,length),bool)
        mask[np.arange(h)[:,None],positions]=False
        scenes=np.empty((h,length,5,8),'f')
        tasks=np.empty((h,length,6),'f')
        scenes[np.arange(h)[:,None],positions]=x
        # Hedef geçmiş kaydındaki ilk sorular son sorgudan bağımsız, cevapsızdır.
        tasks[np.arange(h)[:,None],positions]=sample(bank,src[:,None,None],
                r.integers(1,13,(h,2,3)),r.integers(bank.shape[2],size=(h,2,3))).reshape(h,2,6)
        if length>2:
            seed_hist=int(r.integers(2**31))
            xx,qq,_=training(bank,seed_hist,h*(length-2))
            scenes[mask]=xx; tasks[mask]=qq
            # Yalnız ilk altının hedef dışı yerlerini değiştir. Son 32 görev korunur.
            decoys=(np.arange(h)[:,None],prefix[:,2:])
            scenes[decoys],tasks[decoys]=_decoy_pairs(bank,seed_hist,src,triples[:,-1],ids,s)
        tags=r.integers(1,13,(h,length,4))
        while True:
            coll=(np.diff(np.sort(tags@np.array([1,13,169,2197]),axis=1),axis=1)==0).any(1)
            if not coll.any():break
            tags[coll]=r.integers(1,13,(coll.sum(),length,4))
        ix=r.integers(bank.shape[2],size=tags.shape)
        same=(ix+r.integers(1,bank.shape[2],size=ix.shape))%bank.shape[2]
        cues=np.repeat(sample(bank,0,tags,ix).reshape(h,length,8),2,axis=0)
        fresh=sample(bank,0,tags,same).reshape(h,length,8)
        hist=np.repeat(scenes,2,axis=0)
        taskq=np.repeat(tasks,2,axis=0)
        cue=fresh[np.arange(h)[:,None],positions].reshape(n,8)
    order=r.permutation(n)
    return tuple(a[order] for a in (hist,cues,cue,np.repeat(q,2,axis=0),np.repeat(choices,2,axis=0),key.reshape(n),taskq)),np.argsort(order)

def score(y,c,t):
    assert np.allclose(np.linalg.norm(c,axis=-1),1,atol=1e-5)
    assert np.allclose(np.linalg.norm(y,axis=-1),1,atol=1e-5)
    dots=np.einsum('nd,nkd->nk',y,c)
    assert np.isfinite(dots).all()
    a=dots.argmax(1)
    a[(dots==dots.max(1,keepdims=True)).sum(1)!=1]=-1
    return np.stack([t,a],axis=-1).astype('i1')
