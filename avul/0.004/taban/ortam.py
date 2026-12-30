"""Bu dosya ortam ve ölçüm tarafıdır. Öğrenenlere yalnız etkinlik dizileri gider."""
import numpy as np
SAKLI=np.array([(3,2),(5,3),(6,1),(7,4),(8,2),(8,4)])
ACIK=np.array([(a,b) for a in range(2,12) for b in range(1,a) if a+b<=12 and not (SAKLI==[a,b]).all(1).any()])
def islem(pair,rule):
    a,b=pair[...,0],pair[...,1]
    return np.where(rule,a+b,np.abs(a-b))
def ters(r,p):
    return np.where(r.integers(2,size=(*p.shape[:-1],1))==0,p,p[...,::-1])
def training(bank,seed,n=24000):
    r=np.random.default_rng(seed);a=np.arange(n)
    pairs=ters(r,ACIK[r.random((n,len(ACIK))).argsort(1)[:,:6]])
    count=r.integers(1,6,n); last=r.integers(2,size=n)
    # Geçmişin çeşitli noktalarında değişebilen ilişki. Sinyal veya işaret yok.
    prev=np.cumsum(r.random((n,5))<.14,axis=1)[:,::-1]%2
    mode=(prev+last[:,None])%2
    full=np.concatenate([pairs,islem(pairs,np.c_[mode,last])[...,None]],axis=-1).reshape(n,18)
    m=r.integers(2,size=(n,1))
    j=r.integers(bank.shape[2],size=full.shape)
    data=bank[m,full-1,j]
    data[:,:15]*=(np.arange(15)[None,:]>=15-3*count[:,None])[...,None]
    return data[:,:17].copy(),data[:,17].copy()
def atlas(r,n,sz):
    # Farklı konumlarda aynı ham gözlemin kullanılmasını önler.
    return r.random((n,sz)).argsort(1)[:,:21]
def shuffle(r,z):
    return np.take_along_axis(z,r.random(z.shape).argsort(1),axis=1)
def match(bank,m,seed,n=256):
    r=np.random.default_rng(seed);a=np.arange(n)
    ids=atlas(r,n,bank.shape[2])
    opts=r.random((n,12)).argsort(1)[:,:4]
    key=r.permutation(np.arange(n)%4)
    return bank[m,opts[a,key],ids[:,0]],bank[m,opts,ids[:,1:5]],key
def test(bank,k,seed,n=256):
    r=np.random.default_rng(seed);h=n//2
    assert n%4==0 and k in range(3,11)
    idx=r.random((h,len(ACIK))).argsort(1)
    pairs=ters(r,ACIK[idx[:,:5]])
    q=ters(r,SAKLI[r.integers(len(SAKLI),size=h)] if k==7 else ACIK[idx[:,5]])
    pos=islem(q,1);neg=islem(q,0)
    mask=(np.arange(1,13)[None,:]==pos[:,None])|(np.arange(1,13)[None,:]==neg[:,None])
    foil=(r.random((h,12))+mask*2).argsort(1)[:,:2]+1
    opts=shuffle(r,np.c_[pos,neg,foil])
    ids=atlas(r,h,bank.shape[2])
    src=np.full(h,0 if k in (3,5) else 1) if k<=6 else r.permutation(np.arange(h)%2)
    dst=src if k in (3,4) else 1-src
    # Ayrı hesaplanan ikizler aynı pano düzenini, girdileri ve şıkları paylaşır.
    def twin(v):return np.repeat(v,2,axis=0)
    last=np.arange(n)%2
    op=np.tile(last[:,None],(1,5))
    show=1 if k==8 else (5 if k==9 else 3)
    if k==9: op[:,:3]=1-op[:,:3]
    if k==10: op[:,2]=1-op[:,2]
    choices=twin(bank[dst[:,None],opts-1,ids[:,17:21]])
    key=(twin(opts)==islem(twin(q),last)[:,None]).argmax(1)
    question=twin(bank[dst[:,None],q-1,ids[:,15:17]])
    def form(op,start,end):
        p=twin(pairs);cols=twin(ids)
        z=np.concatenate((p,islem(p,op)[...,None]),-1).reshape(n,15)
        d=bank[twin(src)[:,None],z-1,cols[:,:15]]
        x=np.zeros((n,17,bank.shape[-1]),'f')
        x[:,15-3*(end-start):15]=d[:,3*start:3*end]
        x[:,15:]=question
        return x
    x=form(op,5-show,5)
    extra={}
    if k in (9,10):
        extra['ilk']=form(op,5-show,3)
        stable=np.tile(last[:,None],(1,5))
        extra['temiz']=form(stable,5-show,5)
    return x,choices,key,extra
def score(out,c,key):
    dots=np.einsum('nd,nkd->nk',out,c)
    assert np.isfinite(dots).all()
    ans=dots.argmax(1)
    ans[(dots==dots.max(1,keepdims=True)).sum(1)!=1]=-1
    return np.stack((key,ans),-1).astype('i1')
