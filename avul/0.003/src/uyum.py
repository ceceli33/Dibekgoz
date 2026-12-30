from pilot import *
import tekrar_say
def boards(i,n,aug,tip=1):
    assert tip>=100
    # Her kart bağımsız seçilir. Numaralar yalnız ortamın resim adresleri.
    r=np.random.default_rng([331100,i,n,tip])
    B=24*192
    ids=np.concatenate((np.arange(B).reshape(24,-1),B+np.arange(24*96).reshape(24,-1)),1)[:,:,None]+1
    if not aug:ids=ids[:,:192]
    out=[]
    for g in range(1,9):
        x,z,_,_=panolar.render(r,ids,n,g,0)
        if g>=7:x=panolar.show(x,r.choice([1,2,3,5],n))
        out.append((x[:,:,0],z[:,0]))
    idx=r.permutation(8*n)
    assert all(len(a)==n and len(b)==n for a,b in out)
    return tuple(np.concatenate(k)[idx] for k in zip(*out))
def training(i,k,cols,d,steps,aug):
    a=apply(features(0,k),cols)
    if aug:a=np.vstack((a,apply(features(8,k),cols)))
    j=proj(a,d,.96)
    vis=np.vstack((np.zeros((1,d),'f'),emb(a,j)))
    def stream():
        r=np.random.default_rng(4450+i)
        for epoch in range(1+steps//1024):
            x,z=boards(i,8192,aug,101+epoch)
            u=np.column_stack((x,z))
            for it in range(1024):yield vis[u[r.integers(len(u),size=128)]]
    p=yordam.fit(stream(),i,d,steps)
    return j,p
def first(t):
    i,k,cols,d,steps,aug=t
    j,p=training(*t)
    key=keyof(t)
    store(key,[*j,*p])
    a=calc(i,1,k,cols,j,p)
    b=calc(i,3,k,cols,j,p)
    print(t,np.round(a,3),np.round(b,3),flush=True)
    return dict(t=t,gelisim=a,esalan=b)
def keyof(t):return '_'.join(str(k) if type(k)!=list else ''.join(map(str,k)) for k in t)
def store(name,arr):
    with (C/f'{name}.npz').open('xb') as f:np.savez_compressed(f,*arr)
def load(name):
    with np.load(C/f'{name}.npz') as f:return [f[k] for k in f.files]
def batchrun():
    tests=[(0,k,cols,96,6200,aug) for k,cols,aug in [(5,[1],0),(21,[1],0),(5,[1],1),(21,[1],1),(5,[1,3],1),(21,[1,2],1)]]
    with ProcessPoolExecutor(6) as p:
        res=list(p.map(first,tests))
    evt(14,res[:2]);evt(15,res[2:])
if __name__=='__main__':batchrun()
