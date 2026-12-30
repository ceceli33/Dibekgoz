"""Soru üretme ve dış ölçüm. Kural ve yanıt indeksleri öğrenci arayüzünün dışındadır."""
import numpy as np
from itertools import permutations
import sayi
def perm(r,n,k):return r.random((n,k)).argsort(1)
def repeat(r,n,missing):
    # Aynı sırada farklı çizilmiş tekrarlar. Biri içeride eksik olabilir.
    period=r.integers(2,6,size=n)
    seq=perm(r,n,16)
    i=np.arange(n)
    x=seq[i[:,None],np.arange(13)[None,:]%period[:,None]]
    if missing:
        col=r.integers(3,9,size=n)
        y=x[i,col].copy()
        x[i,col]=-1
    else:y=x[:,12]
    return x[:,:12],y
def convert(r,n):
    # Aynı renk ve biçim dönüşümünü örneklerden yeni karta aktar.
    x=np.full((n,12),-1)
    card=perm(r,n,16)[:,:5]
    f=r.integers(1,4,(n,1))
    g=r.integers(1,4,(n,1))
    z=4*((card//4+f)%4)+(card%4+g)%4
    x[:,3::2]=card
    x[:,4::2]=z[:,:4]
    return x,z[:,-1]
def matrix(r,n):
    # Her iki yönde öznitelik değişir. Son hücre gizli.
    a,b=perm(r,n,4)[:,:3],perm(r,n,4)[:,:3]
    grid=a[:,:,None]*4+b[:,None,:]
    grid=np.where(r.integers(2,size=(n,1,1)),grid,grid.transpose(0,2,1))
    grid=grid.reshape(n,9)
    x=np.full((n,12),-1)
    x[:,4:]=grid[:,:8]
    return x,grid[:,8]
def few(r,n,split):
    # Rastgele renk ve şekil eşlemeleri. Hiçbir yeni sorgu kartı örnek olarak verilmiyor.
    # Diğer iki deneyde kullanılan dairesel dönüşümleri ve dört çevrimleri çıkar.
    perms=np.array([p for p in permutations(range(4))
        if len(set((p[k]-k)%4 for k in range(4)))>1 and any(p[p[k]]==k for k in range(4))])
    assert len(perms)==16
    # Girdiden bağımsız dengeli çıktı. Bileşenler tanıdık, kural çiftleri ayrık.
    blocks=perms[np.array([[2,8,9,13],[3,7,11,12],[4,6,10,15]])]
    assert (np.sort(blocks,axis=1)==np.arange(4)[None,:,None]).all()
    opts=[[(0,0),(1,1),(2,2)],[(0,1),(1,2)],[(2,0),(0,2)],[(2,1),(1,0)]]
    choices=np.array(opts[0 if split==0 else 1 if split<=3 else split-2])
    g=choices[r.integers(len(choices),size=n)]
    cc=blocks[g[:,0],r.integers(4,size=n)]
    ss=blocks[g[:,1],r.integers(4,size=n)]
    i=np.arange(n)
    rc,rs=perm(r,n,4),perm(r,n,4)
    first=rc[:,:3]*4+rs[:,:3]
    rank=r.random((n,16))
    rank[i[:,None],first]=2.
    other=rank.argsort(1)[:,:3]
    pair=np.column_stack((first,other[:,1:]))
    q=other[:,0]
    z=4*cc[i[:,None],pair//4]+ss[i[:,None],pair%4]
    target=4*cc[i,q//4]+ss[i,q%4]
    v=np.full((n,12),-1)
    v[:,1:11:2]=pair
    v[:,2:11:2]=z
    v[:,11]=q
    return v,target
def problem(r,n,area,split):
    if area in (1,2):return repeat(r,n,area==2)
    if area==3:return convert(r,n)
    if area==4:return sayi.adet(r,n)
    if area==5:return matrix(r,n)
    if area==6:
        import transfer
        return transfer.bilesim(r,n,split)
    if area in (7,8):return few(r,n,split)
    raise ValueError(area)
def render(r,bank,n,area,split):
    a,y=problem(r,n,area,split)
    # Aynı örnekte her kart ayrı bir çizim kullanır. Önce seç, sonra sırala.
    assert a.shape==(n,12) and y.shape==(n,)
    assert ((a>=-1)&(a<24)).all() and ((y>=0)&(y<24)).all()
    nc=8 if area==4 else 16
    j=np.arange(n)
    offset=16 if area==4 else 0
    assert ((y>=offset)&(y<offset+nc)).all()
    rr=r.random((n,nc));rr[j,y-offset]=2
    opts=np.column_stack((y,rr.argsort(1)[:,:3]+offset))
    order=perm(r,n,4)
    pos=(order==0).argmax(1)
    opts=opts[j[:,None],order]
    s=perm(r,n,bank.shape[1])[:,:17]
    def lookup(c,st):return bank[c,st].copy()
    x=lookup(a,s[:,:12]);x[a==-1]=0
    ref=lookup(opts,s[:,12:16])
    z=lookup(y,s[:,16])
    assert (opts[j,pos]==y).all() and (np.diff(np.sort(opts,1),axis=1)>0).all()
    return x,z,ref,pos
def show(x,n_support):
    # Tek pozisyon düzeni. İlk k örnek açılır, soru kartı sabit kalır.
    z=x.copy()
    if np.isscalar(n_support):z[:,1+2*n_support:11]=0
    else:z[:,1:11]=np.where((np.arange(10)[None,:]<2*n_support[:,None])[...,None],z[:,1:11],0)
    return z
