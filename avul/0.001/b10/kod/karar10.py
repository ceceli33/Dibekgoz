"""Geliştirme seçimi, önceki altı ölçüt ve beş ayrı araştırma sorusu."""
from deneme10 import *
def choose(rows):
    assert len(rows)==12
    candidates=read(HERE/'aday.json')
    allx={k:mean(rows,k) for k in candidates}
    base=allx[OLD[2]]
    def score(tag):
        v=allx[tag]
        if tag.startswith('avul'):
            return min(v[k+'_new']-v[k+'_'+p]+(0 if k=='move' and p=='A' else .02)
                       for k in ['static','move'] for p in ['A','V','native'])
        if tag.startswith('guven'):
            keys=['old','free','full','content']+(['tasima'] if 'all_tasima' in v else [])
            return min([v['all_gate']-v['all_'+k]+.02 for k in keys]+
                       [v['all_gate']-v['all_'+k] for k in ('swap','equal')]+
                       [v['140_gate']-v['140_old']+.02,v['141_gate']-v['141_free']+.02])
        if tag.startswith('ortak'):
            ok=(v['corrected']>.8 and v['protected']>.9 and v['after']>v['before'] and
                v['avg_last']>.7 and v['avg_last']>v['avg_wrong'] and
                v['avg_last']-v['avg_direct']>=-.02 and v['last0']-v['now0']>=-.02 and
                v['bytes']<=base['bytes'] and v['corrected']>=base['corrected']-.02)
            if not ok and tag!=OLD[2]:return None
            return v['protected']
        if tag.startswith('serbest'):
            return min(v['all_open']-v['all_'+k] for k in ['geo','full'])
        raise ValueError(tag)
    scores={tag:score(tag) for tag in candidates}
    sel=[]
    for group in ['avul','guven','ortak','serbest']:
        sel.append(max([k for k in candidates if k.startswith(group) and scores[k]!=None],key=scores.get))
    return {'secim':sel,'puan':scores}
def assemble(d,models):
    a,g,m,s=models
    assert d[s]['all_full']==d[g]['all_full'] and d[s]['all_geo']==d[g]['all_geo']
    return {**d[a],**d[g],**d[m],**d['iliski'],**{k:y for k,y in d[s].items() if k.endswith('_open')}}
def extra(d):
    a,g,s=d['akis'],d['guven10b'],d['serbest10']
    return {**a,**{'akis_'+k:a['uyar']-a[k] for k in ('kaydir','izsiz','sabit')},
        'geometri':s['all_open']-d[OLD[3]]['all_open'],
        'tekler':s['140_open']-d[OLD[3]]['140_open'],
        'ortaklar':s['141_open']-d[OLD[3]]['141_open'],
        'ek_kaynak':g['all_gate']-d['guven10']['all_gate']}
def assess(rows):
    chosen=read(HERE/'secim.json')['secim']
    x=[assemble(r,chosen) for r in rows]
    before=[assemble(r,OLD) for r in rows]
    case=[]
    for r,z,y in zip(rows,x,before):
        case.append({**extra(r),'koru':z['protected']-y['protected'],
          'onar':z['corrected']-y['corrected'],'farkli':z['140_gate']-y['140_gate'],
          'farkli7':z['140_gate']-z['140_old'],'paylas8':z['141_gate']-z['141_free'],
          'besinci':z['all_gate']-z.get('all_tasima',z['all_gate']),
          'guven_genel':z['all_gate']-y['all_gate'],
          'gorsel_sabit':z['static_new']-y['static_new'],'gorsel_degisen':z['move_new']-y['move_new']})
    # Karşılaştırma doğrudan REV9'dan gelir. Tekil öyküler bağımsız kabul edilmez.
    out=k9.decide(x)
    base=k9.decide(before)
    ids=np.random.default_rng(34190001).integers(0,12,(10000,12))
    def stat(k):
        v=np.array([f[k] for f in case],dtype=float)
        assert np.isfinite(v).all()
        l,u=np.quantile(v[ids].mean(1),[.025,.975])
        return dict(mean=float(v.mean()),lo=float(l),hi=float(u),pos=int((v>0).sum()))
    val={k:stat(k) for k in case[0]}
    def pos(k):return val[k]['lo']>0 and val[k]['pos']>=8
    def keep(k):return val[k]['lo']>=-.02
    # Yeni bir kaynak eklenmişse onu da en az korumak zorunlu.
    if 'all_tasima' in x[0]:
        out['tests'][1]['gate~tasima']=keep('besinci')
        out['gates'][1]=all(out['tests'][1].values())
        out['passed']=all(out['gates'])
    tests=[
        dict(koru=pos('koru'),onar=keep('onar')),
        dict(artis=pos('farkli'),eski=keep('farkli7'),ortak=keep('paylas8')),
        dict(ayirt=val['auc']['lo']>.50,ongoru=pos('akis_sabit')),
        dict(uyum=pos('akis_kaydir'),hata=pos('akis_izsiz')),
        dict(geometri=pos('geometri'),eski=out['gates'][5],secim=chosen[3]=='serbest10')]
    return dict(ana=out,once=base,ek=val,denetim=tests,arastirma=[all(a.values()) for a in tests])
if __name__=='__main__':
    root=Path(sys.argv[1])
    j=sys.argv[2]
    rows=read(root/f'{j}.json')
    if j=='2':
        d=choose(rows);print(d);dump(root/'secim.json',d)
    else:
        d=assess(rows)
        dump(root/f'{j}_karar.json',d)
        print(j,d['ana']['gates'],d['arastirma'],[k for t in d['ana']['tests'] for k,v in t.items() if not v])
