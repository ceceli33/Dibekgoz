from gorme import *
import lab as L,panolar,uzay,secim,istek,istek2,risk,ikiz
def pano(i,s,g,n=256,tip=0):
    r=np.random.default_rng([320033,i,s,g,tip])
    b=paket(s)
    W=b.shape[1]
    ids=1+np.arange(24*W,dtype=np.int32).reshape(24,W,1)
    if tip not in (10,11):
        x,z,ref,pos=panolar.render(r,ids,n,g,min(s,5))
        if g==7:x=panolar.show(x,3)
        if g in [7,8] and tip==1:x=panolar.show(x,r.choice([1,2,3],n))
    else:
        assert s!=0 and g==4
        a,y,o,pos=ikiz.yap(r,n//2,tip==11)
        idx=np.repeat(r.random((n//2,W)).argsort(1)[:,:17],2,axis=0)
        x=ids[a,idx[:,:12]]
        x[a==-1]=0
        z=ids[y,idx[:,16]]
        ref=ids[o,idx[:,12:16]]
    return x[...,0],z[:,0],ref[...,0],pos
def mixed(i,n=6144,tip=1):
    # Only observed cards and actual target images. No options pass into training.
    a=[pano(i,0,g,n,tip)[:2] for g in range(1,9)]
    perm=np.random.default_rng(54313+i).permutation(8*n)
    return tuple(np.concatenate(k)[perm] for k in zip(*a))
def extra(x,k):return panolar.show(x[...,None],k)[...,0]
def pad(a,s):
    out=a.reshape(-1,a.shape[-1])
    return np.vstack([np.zeros((1+(24-len(paket(s)))*paket(s).shape[1],out.shape[1])),out])
def unit(a):return L.unit(a)
def oldh(i,s):
    b=paket(s)[:,:,0,:]
    a=unit(duyu.encode(i,b))
    h=unit(goz(s,1)[:,0].reshape(*a.shape[:2],24))
    mu,w=L.pca(i)
    return pad(unit((np.concatenate([a,h],axis=2)-mu)@w),s).astype('f')
def oldg(i):
    return secim.load('r24','uzay',i)
def oldpred(p,h,x):return uzay.forward(p,h[x])
def gain(y,b,z):return np.sum((unit(b)-unit(y))*unit(z),axis=-1)
def auxfit(i,p,h):
    x,z,_,_=pano(i,0,8,6144,3)
    x0=extra(x,1)
    y,cache=oldpred(p,h,x0)
    y1=oldpred(p,h,extra(x,3))[0]
    X=istek2.features(h[x0],y,cache)
    return risk.fit(X,gain(y,y1,h[z]),2557+i)
def auxscore(a,y,cache):
    return risk.predict(a,istek2.features(cache[0],y,cache))
def correct(y,ref,pos):return L.correct(y,ref,pos)
def base(i,s,n=256):
    p,a=oldg(i)
    h=oldh(i,s)
    hit=[]
    for g in range(1,9):
        x,z,o,t=pano(i,s,g,n)
        if g==8:
            y=oldpred(p,h,extra(x,1))[0]
            ask=istek.decide(a,y)
            f=oldpred(p,h,extra(x,3))[0]
            first=correct(y,h[o],t)
            full=correct(f,h[o],t)
            end=np.where(ask,full,first)
            hit.append(np.stack((first,end,ask,full)))
        else:
            ok=correct(oldpred(p,h,x)[0],h[o],t)
            hit.append(np.tile(ok,(4,1)))
    return np.stack(hit)
def prep():
    import tekrar_say
    a=np.stack([base(i,1) for i in range(12)])
    evt(5,tekrar_say.say(a))
if __name__=='__main__':prep()
