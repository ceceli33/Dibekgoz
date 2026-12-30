"""Yalnız kayıtlı sayımları yeniden değerlendir. Eğitim yapmaz."""
from pathlib import Path
import json,math,sys
root=Path(__file__).resolve().parent
def get(s):return json.loads((root/s).read_text())
def main():
    d=get('kayit/summary.json');r=get('kayit/scores.json')
    t=get('kayit/live.json')['all'];ctrl=get('kayit/extra.json')['all']
    left=get('../0.005/kayit/ortak.json')
    students={f'{g}{i:02d}'for g in 'VUTNEFK'for i in range(12)}
    assert len(r)==168 and {(x['pool'],x['id'])for x in r}=={(j,s)for s in students for j in range(2)}
    bars=[90,90,90,90,80,80,85,80,85,80,90,85,80,80,80,80,85,80,80,75]
    def check(v,n):
        assert len(v)==22 and all(0<=a<=256*n and 100*a>=b*256*n for a,b in zip(v,bars))
        for i in (0,10):assert sum(v[i:i+10])>=2176*n
        assert 0<v[20]<=256*n and v[20]>=v[21] and 100*v[21]>=80*v[20]
    def fields(x):return left['AB'[x['pool']]]['rows'][int(x['id'][1:])]+x['fields']
    for x in r:
        check(fields(x),1)
        assert 0<x['awake']<2560 and 0<=x['second']<=x['awake']
        assert x['first']+x['fix']-x['harm']==x['main']==sum(x['fields'][:10])
        assert math.isclose(x['expected'],x['first']+x['awake']*(x['heavy']-x['first'])/2560)
    for k in ('A','B','all'):
        rows=r if k=='all' else [x for x in r if x['pool']=='AB'.index(k)]
        for key in set(rows[0])-{'fields','id','pool'}:
            assert math.isclose(math.fsum(x[key]for x in rows),d[k][key])
        for g in 'VUTNEFK':
            group=[fields(x)for x in rows if x['id'][0]==g]
            check(list(map(sum,zip(*group))),len(group))
        a=d[k];n=2560*len(rows);on=a['awake']
        assert a['n']==n and a['main']>max(a[v]for v in ['first','pair','previous','left','right','mix','rand'])
        assert .05<=a['second']/on<=.95 and a['early']/on>(n-a['first']-a['early'])/(n-on)
    z=d['all'];n=z['n'];o=z['awake'];f=d['difference']
    assert d['auc']>=.7 and .05<=o/n<=.60 and z['early']/o>=2*(n-z['first']-z['early'])/(n-o)
    assert all(f[k][1]>0 for k in ('first','expected','pair','previous','left','right','rand','mix'))
    assert (z['heavy']-z['main'])*100<=n and 100*z['hidden']>=168*2048
    assert t['ek7']==o and t['ek7']<=.55*t['ek6'] and t['satir']==n
    assert t['dogru7']==z['main']==ctrl['main'] and t['dogru6']==z['previous']
    changes=[sum(x['main']-x['previous']for x in r if x['id']==s)for s in students]
    assert sum(u>0 for u in changes)==d['improved']>=76
    assert d['passed'] and all(d['old5']+d['new5'])
    print('KAYIT • Her havuzda 84/84, eski 5/5, yeni 5/5',z['main'],'/',n)
    print('Çağrı',t['ek6'],t['ek7'],'Yeni algıyla sabit ikili',ctrl['pair_new_g'])
    mat=get('kayit/results.json')
    for a in mat:
        assert a['main']['ok']>=.85*1024 and a['main']['exact']>=.80*1024
        assert a['main']['ok']>=max(a[k]['ok']for k in ('swap','scramble'))+.2*1024
    print('Ayrı matematik pilotu',sum(a['main']['ok']for a in mat),'/ 2048')
    print('AUROC, aralıklar ve çağrı sayaçları kayıttan okundu. Ham karar eşitliği ve eğitim için --tam kullanın.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Python -O kullanmayın')
    main()
