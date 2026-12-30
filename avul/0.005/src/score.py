"""Öğrenciye bağlı olmayan dış puanlayıcı ve karşılaştırmalar."""
import numpy as np
import counts
from gate import gate
from pipeline import (ARMS, GROUPS, JOBS, OUT, POOLS, digest, sizes, load, sha, ok,
                      links10, blocks10, picked, record, read, save, check, log, legacy)

def summarize_old(d):
    legacy._check(d,None)
    return {k:dict(sha256=digest(z),rows=ok(z).sum(-1).tolist()) for k,z in d.items()}

def table(t,raw,old,ref):
    key='AB'[POOLS.index(t)%2]
    names=ARMS if t in 'ABCD' else ('main',)
    result={n:{} for n in names}
    for g,d in raw.items():
        for n in names:
            y,first=d[n],d[n+'_first']
            np.testing.assert_array_equal(y[...,0],d['main'][...,0])
            wrong=~ok(first)
            fixed=wrong & ok(y[:,8])
            rows=np.c_[ok(y).sum(-1),wrong.sum(1),fixed.sum(1)].tolist()
            h=digest(np.concatenate((y,first[:,None]),axis=1))
            result[n][g]=dict(rows=rows,sha256=h)
            flags=gate(old[key],ref[key],y,first)
            for i,r in enumerate(rows):
                own=counts.valid([r],counts.NEW) and counts.valid([ok(old[key][i]).sum(-1).tolist()],counts.OLD)
                assert flags[i]==own
    return result

def population(tables,name):
    return np.array([[[sum(r[:10]) for r in tables[t][name][g]['rows']]
                      for t in 'AB'] for g in GROUPS])
def interval(x):
    draws=np.random.default_rng(9117471).integers(0,12,(20000,12))
    return dict(mean=float(x.mean()),bounds=np.percentile(x[draws].mean(axis=1),[2.5,97.5]).tolist())
def compare(tables):
    d={}
    main=population(tables,'main')
    for n in ('pair','rev9','base','noalt','random','oldread'):
        delta=(main-population(tables,n)).sum(1)
        d[n]=interval(delta.mean(0)*100/5120)
        if n=='base':d['V']=interval(delta[0]*100/5120)
    return d
def sizes_for(blocks):
    result={n:dict(bytes=0,blocks=0,extra=0) for n in ARMS}
    for s in JOBS:
        b,a,l,k=blocks(s)
        m=sizes(b)
        arms=dict(base=(),rev9=l['main'],pair=l['pair'],oldread=k,**links10(l,k))
        for n,path in arms.items():
            idx=(0,*a,*path)
            assert len(set(idx))==len(idx)
            result[n]['bytes']+=sum(m[j] for j in idx)
            result[n]['blocks']+=len(idx)
            result[n]['extra']+=len(path)
    return result
def differences(raw):
    x={n:np.array([[ok(raw[t][g][n]) for t in 'AB']for g in GROUPS]) for n in ARMS}
    out={}
    for n,y in x.items():
        wins=(x['main']&~y).sum((1,3,4))
        losses=(~x['main']&y).sum((1,3,4))
        out[n]=dict(wins=int(wins.sum()),losses=int(losses.sum()),up=int((wins>losses).sum()),
                    down=int((wins<losses).sum()),equal=int((wins==losses).sum()))
    controls={n:sum(int(ok(d[n]).sum()) for t in 'AB' for d in raw[t].values()) for n in ('blank','nocue')}
    controls['trail']=digest(np.stack([raw[t][g]['trail'] for t in 'AB' for g in GROUPS]))
    return dict(changes=out,controls=controls)
def combine_all(old,tables,size,changes):
    metrics=counts.evaluate(old,tables)
    allscores={keys:{n:counts.combine(metrics,keys,n) for n in (('main',) if keys=='efgh' else ARMS)}
               for keys in ('AB','CD','ABCD','efgh') if all(t in tables for t in keys)}
    ci=compare(tables)
    better=allscores['AB']['main']['passed'] and min(ci[n]['bounds'][0] for n in ('pair','V'))>0
    return dict(**allscores,intervals=ci,superiority=bool(better),sizes=size,**changes)
def collect(keys,old,ref):
    raw={t:{g:load(OUT/f'result/{g}{t}.npz') for g in GROUPS} for t in keys}
    return {t:table(t,raw[t],old,ref) for t in keys},raw
def primary():
    check()
    for i in range(2,95):
        assert read(OUT/f'round/{i:03}.json')['onceki']==sha(OUT/f'round/{i-1:03}.json')
    for j,g in enumerate(GROUPS):
        for t,k in enumerate('AB'):
            assert record(81+2*j+t)['ozet']==sha(OUT/f'result/{g}{k}.npz')
    old=load(OUT/'result/old.npz')
    ref=load(OUT/'base/old.npz')
    tables,raw=collect('AB',old,ref)
    common=summarize_old(old)
    size=sizes_for(blocks10)
    diff=differences(raw)
    d=combine_all(common,tables,size,diff)
    log(95,'Öğrenciler ve grup eşikleri',sonuc=d['AB'])
    log(96,'Ham kararlardan ve sayımlardan iki denetim',adet=84*2*len(ARMS))
    log(97,'Düzeltilen ve bozulan kararlar',**diff)
    log(98,'Etkin dizi boyutları',sonuc=size)
    log(99,'Eşleştirilmiş yüzde puan aralıkları',kiyas=d['intervals'])
    check()
    log(100,'A ve B ana kararı',sonuc=d['AB']['main'],ustun=d['superiority'])
    return common,tables,size,diff
def additional(common,tables,size,diff):
    check()
    extra,_=collect('CDefgh',load(OUT/'result/old.npz'),load(OUT/'base/old.npz'))
    tables.update(extra)
    result=combine_all(common,tables,size,diff)
    assert result['AB']['main']==record(100)['sonuc']
    save(OUT/'ozet.json',result)
    save(OUT/'sayim.json',tables)
    return result
