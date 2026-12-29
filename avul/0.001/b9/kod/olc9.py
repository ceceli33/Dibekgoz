"""Gizli ortam, öğrenci çağrısından sonraki sayım ve karşılaştırmalar."""
from temel9 import *
import avul9,guven9,ortak9,iliski9
from egit9 import load
def nearest(v,refs):
    s=unit(v)@unit(refs).transpose(0,2,1)
    assert np.isfinite(s).all()
    return np.where((s==s.max(-1,keepdims=True)).sum(-1)==1,s.argmax(-1),-1)
def panel(i,h,A,p,seed,N,alg=avul9):
    net,V=goz8._old(i)
    out={}
    for j,key in enumerate(('static','move')):
        r=np.random.default_rng(seed)
        clean,y,_=o.board(i,r,N,True)
        idx,_=o.camera(r,clean,32,True)
        if j:
            trigger=r.random(idx.shape)<.1
            trigger[:,:,0]=False
            off=r.integers(1,16,size=idx.shape[:2])[:,:,None]
            idx=(idx+32*off*np.maximum.accumulate(trigger,axis=2))%512
        n=goz8._checked(A,h,idx.reshape(-1,9))[0].reshape(idx.shape[:2])
        u=unit(h)
        prior=prev.old.path(V,u,idx)[0]
        valid=np.arange(7)<n[...,None]
        mem=np.zeros((*valid.shape,32),'f')
        mem[valid]=h[idx[:,:,:7][valid]]
        w=alg.weights(p,mem,n,A)
        assert np.isfinite(w).all() and (w>=0).all() and np.allclose(w.sum(2),1)
        assert (w[~valid]==0).all()
        assert np.allclose(w,alg.weights(p,np.where(valid[...,None],mem,np.nan),n,A),atol=3e-5)
        answers={'new':prev.answer(net,mem,w),'A':goz8._read_A(A,net,h,idx,n),
            'V':prev.old.batch(V,net,h,u,idx,n),'native':prev.old.batch(V,net,h,u,idx,prior),
            'first':prev.old.batch(V,net,h,u,idx,np.ones_like(n))}
        for a,b in answers.items():out[key+'_'+a]=(b==y).mean()
        out[key+'_cost']=n.sum(1).mean()
        out[key+'_nativecost']=prior.sum(1).mean()
    return out
def trial(r,h,b,n,d,share):
    k,v,q,_,_,_,ref,t=deneyim8.episode(r,h,32,b,n,d,share,False)
    rows=np.arange(b)[:,None]
    perm=r.random(ref.shape[:2]).argsort(1)
    return k,v,q,ref[rows,perm],perm.argsort(1)[rows,t]
def trust(i,h,old,S,p,seed,B,alg=guven9,free=None):
    parts=[];labels=[]
    for d in [0,1]:
        for n in (2,4,6):
            for share in (0,1):
                tag=d*100+n*10+share
                k,v,q,ref,t=trial(np.random.default_rng(seed+tag),h,B,n,d,share)
                parts.append((k,v,q,ref,t));labels.append(tag)
    # Soru türleri gizli, yer değiştirilmiş güven yöntem payları tüm koşulları karıştırır.
    k,v,q=[np.concatenate([a[j] for a in parts]) for j in range(3)]
    pred=[];pay=[];arms=[]
    for j in range(0,len(k),B):
        ans,w,y=alg.infer(p,k[j:j+B],v[j:j+B],q[j:j+B],old,S)
        assert np.allclose(w.sum(2),1) and (w>=0).all()
        pred.append(ans);pay.append(w);arms.append(y)
    pred,w,y=map(np.concatenate,(pred,pay,arms))
    one=alg.infer(p,k[:19],v[:19],q[:19,:1],old,S)[0]
    assert np.allclose(one,pred[:19,:1],atol=4.e-5)
    mix=np.random.default_rng(seed+500).permutation(len(k))
    obs={'gate':pred,'swap':(y*w[mix,...,None]).sum(2),'equal':y.mean(2),
        'geo':serbest8.predict(k,v,q)}
    if free is not None:
        obs['open']=free.predict(k,v,q)
        assert np.allclose(obs['open'][:11,:1],free.predict(k[:11,::-1],v[:11,::-1],q[:11,:1]),atol=4e-5)
    for j,name in enumerate(alg.METHODS):obs[name]=y[:,:,j]
    result={}
    for name,value in obs.items():
        hit=np.stack([nearest(value[j*B:(j+1)*B],a[-2])==a[-1] for j,a in enumerate(parts)])
        result['all_'+name]=hit.mean()
        for tag in (140,141):result[str(tag)+'_'+name]=hit[labels.index(tag)].mean()
        for size in (2,4,6):result['size'+str(size)+'_'+name]=hit[[t%100//10==size for t in labels]].mean()
    for j,name in enumerate(alg.METHODS):
        result['share_'+name]=w[:,:,j].mean()
        result['std_'+name]=w[:,:,j].std()
    return result
def write9(model,state,k,v,ctx,mask):
    return model.write(state,np.where(mask[...,None],k,0.),np.where(mask[...,None],v,0.),ctx,mask)
def four(i,h,S,seed,B,model=ortak9,archive=None):
    r=np.random.default_rng(seed)
    ctx=r.random((B,16)).argsort(1)[:,:4]
    ids=r.random((B,32)).argsort(1)
    teach=h[ctx*32+ids[:,:4]];test=h[ctx*32+ids[:,4:8]]
    state=model.init(B)
    record=[];out={}
    for j in range(4):
        # Katılımcıların yarısında iki bileşenli, yarısında tek ipucu. Yerleri her bölümde yeniden karışır.
        parts=[trial(r,h,B//4,4,d,s) for d in (0,1) for s in (0,1)]
        order=r.permutation(B)
        k,v,q,refs,t=[np.concatenate(g)[order] for g in zip(*parts)]
        mask=S.select(k,v)
        state=write9(model,state,k,v,teach[:,j],mask)
        base=S.recall(k,v,mask,q)
        before=model.read(state,q,test[:,j])
        record.append((q,refs,t,nearest(base,refs)==t,nearest(before,refs)==t))
    restored=np.frombuffer(state.tobytes(),state.dtype).copy().reshape(state.shape)
    out['bytes']=state.nbytes//B
    assert not model.read(model.init(B),q,test[:,3]).any()
    for j,(q,refs,t,pre,first) in enumerate(record):
        y=model.read(restored,q,test[:,j])
        assert np.allclose(y[:9,:1],model.read(restored[:9],q[:9,:1],test[:9,j]),atol=2.e-5)
        assert np.array_equal(y,model.read(state,q,test[:,j]))
        if archive is not None and j==0:np.savez(archive,w=restored,q=q,c=test[:,j],y=y)
        out['last'+str(j)]=(nearest(y,refs)==t).mean()
        out['wrong'+str(j)]=(nearest(model.read(restored,q,test[:,(j+1)%4]),refs)==t).mean()
        out['now'+str(j)]=first.mean()
        out['direct'+str(j)]=pre.mean()
    for k in ('last','now','wrong','direct'):out['avg_'+k]=np.mean([out[k+str(j)] for j in range(4)])
    return out

def repair(i,h,S,seed,B,model=ortak9,novel=False):
    r=np.random.default_rng(seed)
    # Dört ipucu, dört karşılık, her biri üç kez. Başlangıçta rastgele seçilen bir ipucunun
    # tüm karşılıkları yanlış. Kontrol kopyasında aynı ipucunun ilk karşılığı doğru.
    pool=r.random((B,16)).argsort(1)
    rows=np.arange(B)[:,None]
    x,y=pool[:,:4],pool[:,4:8]
    which=r.integers(0,4,(B,1));other=(which+r.integers(1,4,(B,1)))%4
    contexts=pool[:,8:12]
    style=r.random((B,32)).argsort(1)
    tags=h[contexts*32+style[:,:4]]
    ctx=h[contexts[:,0]*32+style[:,4]]
    q=h[x[rows,which]*32+style[:,5:6]]
    perm=r.random((B,4)).argsort(1)
    refs=h[y[rows,perm]*32+style[:,6:10]]
    truth=perm.argsort(1)[rows,which]
    def obs(g,label,a,b):
        return h[x[rows,g]*32+style[:,a:a+12]],h[y[rows,label]*32+style[:,b:b+12]]
    def learn(state,k,v):return write9(model,state,k,v,tags[:,0],S.select(k,v))
    def check(state):return (nearest(model.read(state,q,ctx),refs)==truth)[:,0]
    g=r.random((B,12)).argsort(1)%4
    bad=np.where(g==which,other,g)
    if novel:
        def obs(g,label,a,b,turn=0):
            offset=10+turn*7
            return (h[x[rows,g]*32+style[:,offset+np.arange(12)%7]],
                    h[y[rows,label]*32+style[:,offset+(np.arange(12)+4)%7]])
    state=learn(model.init(B),*obs(g,bad,10,19))
    good=learn(model.init(B),*obs(g,g,10,19))
    start=check(state);ok=check(good)
    for turn in range(2):
        g=r.random((B,12)).argsort(1)%4
        noise=(r.random(g.shape)<.2)*r.integers(1,4,g.shape)
        k,v=obs(g,(g+noise)%4,10,19)
        # Yeni stil seçimi geçmiş ile aynı kimlikleri doğrudan kopyalamaz.
        k=h[x[rows,g]*32+style[:,10:22][:,np.roll(np.arange(12),turn+2)]]
        v=h[y[rows,(g+noise)%4]*32+style[:,19:31][:,np.roll(np.arange(12),turn+3)]]
        if novel:k,v=obs(g,(g+noise)%4,10,19,turn+1)
        state=learn(state,k,v);good=learn(good,k,v)
    immediate=check(state)
    for j in range(1,4):
        k,v,*_=trial(r,h,B,4,0,0)
        mask=S.select(k,v)
        state=write9(model,state,k,v,tags[:,j],mask)
        good=write9(model,good,k,v,tags[:,j],mask)
    end=check(state);stable=check(good)
    return dict(before=start.mean(),immediate=immediate.mean(),after=end.mean(),
        corrected=(end&~start).sum()/max(1,(~start).sum()),protected=(stable&ok).sum()/max(1,ok.sum()),
        unhurt=ok.mean(),harm=(ok&~stable).mean(),delayed=(immediate&~end).mean())
