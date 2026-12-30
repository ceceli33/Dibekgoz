"""Eş kopyada ek kanalı dene. Girdiler ağırlıklar, gözlenen panolar ve üç rastgelelik kaynağı."""
import numpy as np
from plastic import prepare,coverage,hidden,check,trials,append,practice

def masked(p,visible,r):
    shown,query,seen=hidden(visible,r)
    # Zorluk sırası gizlenen sonuç ölçülmeden önce kalan satırlardan gelir.
    hardness=coverage(p,*prepare(p,shown))
    difficult=np.zeros(len(visible),bool)
    difficult[np.argsort(-hardness,kind='stable')[:len(visible)//4]]=True
    return (shown,query,seen),difficult

def errors(p,full,cut):
    return np.column_stack([check(p,cut),coverage(p,*prepare(p,full))]).astype('d')

def difference(current,proposed,hard):
    pair=current-proposed
    joint=pair.mean(1)
    se=joint.std(ddof=1)/np.sqrt(len(joint))
    return dict(gizli=pair[:,0].mean(),uyum=pair[:,1].mean(),zor=pair[hard,0].mean(),
        kalan=pair[~hard,0].mean(),kazanc=joint.mean(),se=se,alt=joint.mean()-1.96*se,
        ayrisan=int((np.abs(pair[:,0])>1.e-5).sum()))

def favorable(d):
    return bool(d['alt']>.005 and d['gizli']>0 and d['uyum']>0 and d['kalan']>=-.01 and d['zor']>=-.01)

def propose(p,x,rng):
    u,m=prepare(p,x)
    hard=np.argsort(-coverage(p,u,m),kind='stable')[:len(x)//4]
    for j in range(3):
        # Bir tam dağılım ve iki farklı ağırlıkta zor örnek tekrarı.
        pool=np.r_[np.arange(len(x)),np.tile(hard,3*j)]
        ix=rng.choice(hard if j else len(x),256,replace=False)
        c=trials(p,u[ix],m[ix],rng,384)
        yield practice(append(p,c),u[pool],m[pool],rng,480)

def run(p,x,rng,select_mask,confirm_mask):
    assert x.shape==(16384,5,8)
    a,b,c=np.split(x,[8192,12288])
    cut,hard=masked(p,b,select_mask)
    start=errors(p,b,cut)
    choices=[]; stats=[]
    for q in propose(p,a,rng):
        choices.append(q)
        stats.append(difference(start,errors(q,b,cut),hard))
    i=max(range(len(stats)),key=lambda j:stats[j]['alt'])
    q=choices[i]
    # Yalnız seçilmiş tek aday ikinci bölümde ölçülür.
    last,hard2=masked(p,c,confirm_mask)
    end=difference(errors(p,c,last),errors(q,c,last),hard2)
    accept=favorable(stats[i]) and favorable(end)
    final=q if accept else p
    return final,q,dict(denemeler=stats,secilen=i,kontrol=end,kabul=accept,
        ilk=favorable(stats[i]),son=favorable(end),once=len(p['offset']),sonra=len(final['offset']))
