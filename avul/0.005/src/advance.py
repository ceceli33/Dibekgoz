"""Yalnız mevcut öğrenci, algılanan panolar ve deterministik rastgele kaynak."""
import numpy as np
from itertools import combinations
import transfer,group59,relay,plastic,joint59
def tag(k):return ''.join(map(str,k)) or '0'
def subsets(ids):
    return [z for n in range(1,len(ids)+1) for z in combinations(ids,n)]
def err(y,gold):
    return np.log1p(np.square(y-gold).sum(1).astype('d')/.09**2)
def score(values,part):
    return {k:err(v,part[2]) for k,v in values.items()}
def compare(losses,g):
    result={}
    for k,v in losses.items():
        d=losses[()]-v
        gs=np.array([d[g==j].mean() for j in range(3)])
        assert np.isfinite(gs).all()
        se=d.std(ddof=1)/np.sqrt(len(d))
        # Bir dilimin bozulması ve tek gözlemde büyük zarar ayrı izlenir.
        downside=float((d<-.25).mean())
        result[k]=dict(ort=d.mean(),grup=gs,se=se,zarar=downside,
            puan=d.mean()-.5*se+.12*gs.min()-.04*downside,
            uygun=bool(d.mean()>=-.015 and gs.min()>=-.06))
    return result
def learn(blocks,active,spare,x,s,kw):
    assert x.shape==(35840,5,8)
    parts=np.split(x,[24576,27648,31744])
    a,b,c,d=[plastic.hidden(t,r) for t,r in zip(parts,s[:4])]
    root=blocks[0]
    model,lab=group59.fit(root,a[0])
    other=plastic.hidden(parts[1],s[4])
    def assign(t):return group59.assign(root,t[0],model)
    def prev(t):return transfer.assign(root,t[0],(model['ortalama'],model['yon'],model['kesim']))
    gb,gc=assign(b),assign(c)
    equal=[int((prev(b)==prev(other)).sum()),int((gb==assign(other)).sum())]
    counts=np.bincount(lab,minlength=3)
    assert np.array_equal(counts,[8192]*3)
    # Her yeni blok bütün deneyim türlerini görür. Vurgu sırası rastgele.
    seq=np.random.default_rng(s[5]).permutation(3)
    allidx=np.arange(len(lab));allocation=[]
    def fit(j,ids,cfg):
        blocks[j]=relay.fit(*(t[ids] for t in a),seed=s[6+j-4],batch_seed=s[10+j-4],steps=2050,**cfg)
        allocation.append(np.bincount(lab[ids],minlength=3))
    fit(4,allidx,kw)
    fit(5,np.r_[allidx,np.flatnonzero(lab==seq[0])],dict(kw,shrink=.82))
    fit(6,np.r_[allidx,np.flatnonzero(lab==seq[1])],dict(kw,shrink=.95,bias=0.))
    trio=(4,5,6)
    rev=[(),trio]+subsets(spare)
    shadow=joint59.multi(blocks,active,rev,*b[:2])
    lb=score(shadow,b)
    back=max(subsets(spare),key=lambda k:lb[()].mean()-lb[k].mean()) if spare else ()
    def differing(part):
        z=np.stack([relay.predict(blocks[j],*part[:2]) for j in trio])
        return np.max(np.square(z-np.roll(z,1,axis=0)).sum(2),0)>.15**2
    rate=float(differing(b).mean())
    retry=rate>.10 or lb[trio].mean()>=lb[()].mean()
    hard=np.array([],dtype=int)
    if retry:
        # Yalnız üretim panolarında çelişen örnekleri tekrar göster.
        sample=np.random.default_rng(s[14]).choice(len(lab),4096,replace=False)
        sub=[t[sample] for t in a]
        gap=differing(sub)
        hard=sample[gap]
        fit(7,np.r_[allidx,np.tile(hard,4)],dict(kw,cells=7,shrink=.9))
    allnew=trio+(7,)*int(retry)
    broad=allnew+back
    options=list(dict.fromkeys([(),*subsets(allnew),*([back,broad] if back else [])]))
    cs=score(joint59.multi(blocks,active,options,*c[:2]),c)
    scores=compare(cs,gc)
    def best(menu):return max(menu,key=lambda k:scores[k]['puan'])
    single=best([k for k in options if len(k)==1 and k[0]>=4])
    pair=best([k for k in options if len(k)==2 and k[0]>=4])
    eligible=[k for k in options if scores[k]['uygun']]
    leader=best(eligible)
    close=[k for k in eligible if scores[k]['puan']>=scores[leader]['puan']-.012]
    # Eşdeğere yakın puanlarda yeni kaynak sayısı, ardından puan.
    primary=max(close,key=lambda k:(sum(j>=4 for j in k),scores[k]['puan']))
    # Kontrol açıldıktan sonra yeni aday seçimi yapılmaz.
    checked=list(dict.fromkeys([(),primary,single,pair,trio,allnew,broad,back]))
    gd=assign(d)
    ds=score(joint59.multi(blocks,active,checked,*d[:2]),d)
    status=compare(ds,gd)
    main=primary if status[primary]['uygun'] else ()
    # Karşılaştırma kolları, en yüksek puanlı tekliyi ve ikiliyi zorunlu çalıştırır.
    arms=dict(prev=(),main=main,single=single,pair=pair,three=trio,new=allnew,revisit=broad,old=back)
    out=dict(etkin=active,yedek=spare,geri_aday=back,tekrar=bool(retry),uyusmazlik=rate,zor=len(hard),
        grup_tekrar=equal,kume_boyut=counts,tahsis=allocation,secim={tag(k):v for k,v in scores.items()},
        kontrol={tag(k):v for k,v in status.items()},ilk=primary,kollar=arms,
        inceleme={tag(k):v.mean() for k,v in lb.items()},
        bayt={str(j):sum(t.nbytes for t in p.values()) for j,p in blocks.items()})
    arrays=dict(**model,egitim=lab.astype('i1'),inceleme=gb.astype('i1'),secim=gc.astype('i1'),kontrol=gd.astype('i1'),zor=hard,
        **{'sec'+tag(k):v for k,v in cs.items()},**{'son'+tag(k):v for k,v in ds.items()})
    return out,arrays
