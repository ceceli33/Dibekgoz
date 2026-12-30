"""Arama yalnız salt okunur parametreler, görünür satırlar ve bağımsız rastgelelik alır."""
import numpy as np
import probe,plastic
from compose import forward
from redundant import redundancy

def attach(p,t):
    a=plastic.append(p,t['out'][:,[-1]])
    a['offset'][-1]=t['offset'][-1]
    return a

def trimmed(p,u,m):
    z=forward(p,u[:,:,:3])[0]
    err=2*np.log1p(((z-u[:,:,3,None])/p['scale'])**2/3)*m[:,:,None]
    return (err.sum(1)-err.max(1)).min(1)/(m.sum(1)-1).clip(1)

def search(p,x,gen,mask,final,second):
    assert x.shape==(16384,5,8)
    a,b,c=np.split(x,[8192,12288])
    u,m=plastic.prepare(p,a); vals=u[:,:,:3][m].ravel()
    cut,hard=probe.masked(p,b,mask)
    start=probe.errors(p,b,cut)
    models={};stats={};k=len(p['offset'])
    def add(key,q):
        assert key not in models
        models[key]=q
        err=probe.errors(q,b,cut)
        d=probe.difference(start,err,hard)
        n=len(q['offset'])-k
        stats[key]=dict(**d,sayi=n,uzaklik=redundancy(q,vals)[k:].min(),
                        kayip=err.mean(0),puan=d['alt']-.005*(n-1),olur=probe.favorable(d))
    for j,q in enumerate(probe.propose(p,a,gen)):
        add(str(j),q)
    lead=max(stats,key=lambda t:stats[t]['alt'])
    best=stats[lead];root=models[lead]
    retry=bool(not any(t['olur'] for t in stats.values()) or best['kayip'][0]>.85 or best['kayip'][1]>.54)
    for j in range(3):
        for h in range(j):add(str(h)+str(j),attach(models[str(h)],models[str(j)]))
    if retry:
        # İkinci dalga. En pahalı tek satırı çıkardıktan sonra kalan zorluk.
        for j,z in enumerate((p,root),3):
            residual=trimmed(z,u,m)
            high=np.argsort(-residual,kind='stable')[:1024]
            pool=np.r_[np.arange(len(m)),np.tile(high,6)]
            ix=second.choice(high,256,replace=False)
            w=plastic.trials(z,u[ix],m[ix],second,768)
            t=plastic.practice(plastic.append(z,w),u[pool],m[pool],second,720)
            add(str(j),attach(p,t));add(lead+str(j),attach(root,t))
    def rank(limit):
        eligible=[t for t,d in stats.items() if d['olur'] and d['sayi']<=limit]
        if not eligible:return None
        peak=max(stats[t]['puan'] for t in eligible)
        return max((t for t in eligible if stats[t]['puan']>=peak-.005),
            key=lambda t:(-stats[t]['sayi'],stats[t]['uzaklik'],stats[t]['alt']))
    selected=[rank(2),rank(1),lead]
    last,hard2=probe.masked(p,c,final)
    before=probe.errors(p,c,last);confirmed={};answers=[];kept=[]
    for t in selected:
        if t is not None and t not in confirmed:
            confirmed[t]=probe.difference(before,probe.errors(models[t],c,last),hard2)
        accept=t is not None and stats[t]['olur'] and probe.favorable(confirmed[t])
        answers.append(models[t] if accept else p)
        kept.append(t if accept else None)
    return answers,dict(tekrar=retry,baslangic=start.mean(0),adaylar=stats,
        secilen=selected,korunan=kept,son_kontrol=confirmed)
