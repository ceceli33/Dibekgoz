"""Sırasıyla 100 taze veri partisi. İki ortak sinir ağı. Sınav girişi yok."""
from env import *
import neuron
from fit import signature
import hashlib
def init(f,n,k,r):
    a=np.log1p(10*f)
    return dict(mu=a.mean(0),sd=np.maximum(.005,a.std(0)),u=r.normal(size=(f.shape[1],n))/np.sqrt(f.shape[1]),
       v=np.zeros(n),w=r.normal(size=(n,k))*.09,b=np.zeros(k))
def update(m,x,y,weight,history,rate):
    a=np.clip((np.log1p(x*10)-m['mu'])/m['sd'],-6,6)
    h=np.tanh(a@m['u']+m['v'])
    l=h@m['w']+m['b']
    v=np.exp(l-l.max(1,keepdims=True));v/=v.sum(1,keepdims=True)
    diff=(v-y)*weight[:,None]/max(1e-10,weight.sum())
    d=(diff@m['w'].T)*(1-h*h)
    for k,grad in dict(u=a.T@d,v=d.sum(0),w=h.T@diff,b=diff.sum(0)).items():
        a1,a2=history.get(k,(0,0))
        a1=.88*a1+.12*grad;a2=.98*a2+.02*grad**2
        history[k]=a1,a2
        m[k]-=rate*a1/(np.sqrt(a2)+1e-7)
    return float(np.sum(-y*np.log(v+1e-16)*weight[:,None])/max(1.e-10,weight.sum()))
def samples():
    d={};manifest={}
    for i,s in enumerate(p.JOBS):
        raw=p.load(D/f'cache/{s}.npz')
        manifest[s]=signature(raw)
        for k,x in raw.items():
            if k not in d:d[k]=np.empty((100,84,64)+x.shape[1:],x.dtype)
            d[k][:,i]=x.reshape(100,64,*x.shape[1:])
    return {k:x.reshape(100,-1,*x.shape[3:]) for k,x in d.items()},manifest
def train(d,dest,seed,swap=False):
    dest.mkdir()
    r=np.random.default_rng(seed)
    # Ölçekler yalnız ilk turdaki gözlemlerden.
    g=init(d['f'][0],24,2,r);h=init(d['z'][0],40,3,r)
    gs={};hs={};prev=None
    if not swap:np.savez(dest/'init_g.npz',**g);np.savez(dest/'init_h.npz',**h)
    freq=np.ones(2)
    for j in range(100):
        f,z,hit,dev=[d[key][j] for key in ('f','z','hit','dev')]
        if swap:
            order=np.random.default_rng(960061793+j).permutation(len(f))
            hit=hit[order];dev=dev[order]
        label=(~hit[:,0]).astype(int)
        freq+=np.bincount(label,minlength=2)
        wg=freq.sum()/freq[label]/2
        yg=np.eye(2)[label]
        # Eşit başarıdaki adayların tümüne aynı hedef payı, fark taşımayan örnekleri ele.
        yh=hit/np.maximum(1,hit.sum(1,keepdims=True))
        wh=hit.any(1)&(~hit).any(1)
        before_g=signature(g);before_h=signature(h)
        rate=.0045*(1-.75*j/99)
        batch_loss=[]
        for ix in np.array_split(r.permutation(len(f)),8):
            loss_g=update(g,f[ix],yg[ix],wg[ix],gs,rate)
            loss_h=update(h,z[ix],yh[ix],wh[ix],hs,rate)
            batch_loss.append([loss_g,loss_h])
        if not swap:
            assert before_g!=signature(g) and before_h!=signature(h)
            fpath=dest/f'{j+1:03}.json'
            p.save(fpath,dict(tur=j+1,onceki=prev,ilk_ve_son=[[before_g,before_h],[signature(g),signature(h)]],
                sayi=len(f),ayrisan=int(wh.sum()),ilk_hata=label.sum(),parti_kayip=np.mean(batch_loss,0),
                veri=signature({k:q[j] for k,q in d.items()})))
            prev=p.sha(fpath)
            if (j+1)%10==0:print(j+1,prev,flush=True)
    for name,m in [('g',g),('h',h)]:np.savez(dest/f'{name}.npz',**m)
    return g,h
if __name__=='__main__':
    d,meta=samples()
    dest=D/sys.argv[1]
    dest.mkdir()
    p.save(dest/'experience.json',meta)
    train(d,dest/'steps',int(sys.argv[2]))
    train(d,dest/'control',int(sys.argv[2]),True)
