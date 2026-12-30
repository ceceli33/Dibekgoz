"""Bağımsız, yalnız tamsayı ve Python standart kitaplığıyla tekrar sayım."""
import json
from pathlib import Path

OLD=(90,90,90,90,80,80,85,80,85,80)
NEW=(90,85,80,80,80,80,85,80,80,75)
GROUPS='VUTNEFK'
ARMS=('main','base','rev9','pair','noalt','random','readpair','oldread','focus','uniform','allnew')
NAMES=[f'{g}{i:02d}' for g in GROUPS for i in range(12)]

def valid(rows,bars):
    den=256*len(rows)
    assert len(rows) in (1,12) and all(len(r)==(10 if bars==OLD else 12) for r in rows)
    for r in rows:
        assert all(type(k) is int and 0<=k<=256 for k in r)
        if bars==NEW:
            assert max(0,r[8]+r[10]-256)<=r[11]<=min(r[10],r[8])
    hits=[sum(v) for v in zip(*rows)]
    if any(100*h<bar*den for h,bar in zip(hits,bars)):return False
    if 100*sum(hits[:10])<85*den*10:return False
    return bars==OLD or (hits[10]>0 and 100*hits[11]>=80*hits[10])

def evaluate(old,tables):
    # İlk 10 için referans eşitliği ayrıca karar dizisinin tam özetiyle doğrulanır.
    assert set(old)=={'A','B'}
    for o in old.values():
        assert len(o['rows'])==12 and valid(o['rows'],OLD)
    out={}
    for t,table in tables.items():
        assert set(table)==set(ARMS if t in 'ABCD' else ('main',))
        ref=old['AB'['ABCDefgh'.index(t)%2]]['rows']
        out[t]={}
        for name,records in table.items():
            assert set(records)==set(GROUPS)
            failed=[]
            groups=[]
            total=0
            for g in GROUPS:
                rows=records[g]['rows']
                assert len(rows)==12
                if not valid(rows,NEW):groups.append(g)
                for i,row in enumerate(rows):
                    total+=sum(row[:10])
                    if not (valid([ref[i]],OLD) and valid([row],NEW)):
                        failed.append(f'{g}{i:02d}')
            out[t][name]=dict(failed=failed,groups=groups,correct=total)
    return out

def combine(metrics,keys,name='main'):
    rows=[metrics[t][name] for t in keys]
    fail=sorted(set().union(*(r['failed'] for r in rows)))
    passed=84-len(fail)
    return dict(n=passed,correct=sum(r['correct'] for r in rows),failed=fail,
                passed=bool(passed==84 and not any(r['groups'] for r in rows)))

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))

def review(here):
    root=here/'kayit'
    old=read(root/'ortak.json')
    ref=read(here.parent/'0.004/kayit/kararlar.json')
    for k in 'AB':assert old[k]['sha256']==ref[k]['ana']
    tables={t:read(root/f'{t}.json') for t in 'ABCD'}
    tables.update(read(root/'gecmis.json'))
    assert set(tables)==set('ABCDefgh')
    metrics=evaluate(old,tables)
    summary=read(root/'ozet.json')
    for keys in ('AB','CD','ABCD','efgh'):
        for name in (ARMS if keys!='efgh' else ('main',)):
            assert combine(metrics,keys,name)==summary[keys][name]
    return summary

def show(d,label):
    print(label,flush=True)
    for key,title in [('AB','Ana A+B'),('CD','Ek C+D'),('ABCD','Dört havuz'),('efgh','Eski dört havuz')]:
        r=d[key]['main']
        print(f"{title:18s} {r['n']}/84   {r['correct']}/{215040*len(key)}   "
              f"{100*r['correct']/(215040*len(key)):.3f}%   "
              f"{'GEÇTİ' if r['passed'] else 'GEÇMEDİ'}   {','.join(r['failed'])}",flush=True)
    print('A+B ikiliye göre doğru farkı',d['AB']['main']['correct']-d['AB']['pair']['correct'])
    print('Etkin dizi baytı',d['sizes']['main']['bytes'],'• Genel üstünlük',d['superiority'],flush=True)
