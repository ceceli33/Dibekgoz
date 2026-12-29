"""AVUL 0.002 · saklanan puanlardan bağımsız doğrulama. Python sayim.py CIKTI."""
import json
from pathlib import Path
import sys
import numpy as np

NAMES = ('son', 'cogunluk', 'hareketli', 'eski', 'sifir', 'ozgur')
KEYS = ('degisim', 'hata', 'ikiz', 'dengeli')
DRAW = np.random.default_rng(288204).integers(12, size=(10000, 12))

def check(where, x, y):
    if isinstance(x, dict):
        for key, v in x.items():
            check(f'{where}.{key}', v, y[key])
    elif x is None or isinstance(x, bool):
        if x is not y:
            raise ValueError((where, x, y))
    else:
        a, b = np.asarray(x), np.asarray(y)
        if a.shape != b.shape or not np.allclose(a, b, atol=1e-12, rtol=0):
            raise ValueError((where, x, y))

def mask(pool, i):
    # Sadece iki ortak bozulmanın maskesini geri kur. Puanlardan
    # benzerlik tahmin ederek grup tanımlama ve dosyadan maske okuma yok.
    n = 640
    r = np.random.default_rng(90700000+pool*10000+i)
    r.integers(6,21,n)
    r.random(n)
    prob = r.uniform(.03,.42,(n,1))
    r.random((n,20))
    r.integers(1,16,(n,20))
    r.integers(16,size=n)
    r.random((n,20))
    r.integers(1,16,(n,20))
    r.integers(1,16,n)
    r.random((n,32))
    return r.random((n,2)) < prob

def stats(pair):
    n = pair.shape[1]
    if n == 0:
        return None
    a, b = pair
    yes, no = int(np.count_nonzero(a>0)), int(np.count_nonzero(b<0))
    delta = a-b
    wins = np.count_nonzero(delta>1e-9)
    ties = n-wins-np.count_nonzero(delta< -1e-9)
    return dict(degisim=yes/n, hata=no/n, ikiz=(2*wins+ties)/(2*n),
                dengeli=(yes+no)/(2*n), adet=n)

def ci(x):
    v = np.asarray(x, dtype='d')
    if v.shape != (12,):
        raise ValueError('On iki öğrenci gerekli')
    b = np.add.reduce(v[DRAW], axis=1)/12.
    q = np.percentile(b, [2.5,97.5])
    return [float(np.mean(v)), *map(float,q), int(np.count_nonzero(v>.5))]

def audit(folder, index):
    report = json.loads((folder/'rapor'/f'{index}.json').read_text('utf-8'))
    if len(report['satir'])!=12 or set(report['ozet']) != set(NAMES):
        raise ValueError('Beklenen kol ya da satır sayısı yanlış')
    data = {}
    for label in NAMES:
        rows = []
        for i in range(12):
            path = folder/'sayilar'/str(index)/label/f'{i:02}.npy'
            a = np.load(path, allow_pickle=False)
            if a.shape!=(2,640,3) or not np.isfinite(a).all() or np.max(abs(a))>2.000001:
                raise ValueError(path)
            rows.append(a)
        data[label] = np.stack(rows)
    calc = {}
    measures = {}
    for label, all_scores in data.items():
        rows = []
        hits = np.zeros(2, int)
        for i, x in enumerate(all_scores):
            same = mask(index, i)
            end, both = same[:,1], np.all(same,axis=1)
            for t, common in enumerate((np.ones(640,bool),same[:,0],same[:,1] if label=='son' else both)):
                diff = x[0,common,t]-x[1,common,t]
                if np.any(abs(diff)>=1e-5):
                    raise ValueError((label, i, 'Gözlem eşitliği', t))
            final = x[:,:,2]
            signs = np.array([[1],[-1]])
            success = signs*final>0
            copy = signs*data['son'][i,:,:,2]>0
            hits += success.sum(axis=1)
            row = stats(final)
            row.update(ilk=stats(x[:,:,0]), tek=stats(x[:,:,1]),
                       ayni_son=stats(final[:,end]), ayni_iki=stats(final[:,both]),
                       yalniz_son_ayni=stats(final[:,end & ~both]),
                       son_farkli=stats(final[:,~end]), tam_ayni=int(both.sum()),
                       kurtarilan=int(np.sum(success & ~copy)),
                       bozulan=int(np.sum(copy & ~success)))
            check(f'{index}.{label}.{i}', row, report['satir'][i][label])
            rows.append(row)
        measures[label] = rows
        summary = {k:ci([row[k] for row in rows]) for k in KEYS}
        for group in ('ilk','tek','ayni_son','ayni_iki','yalniz_son_ayni','son_farkli'):
            if all(row[group] for row in rows):
                summary[group] = {k:ci([row[group][k] for row in rows]) for k in KEYS}
        for group, name in ((None,'fark'),('ayni_son','ayni_fark')):
            def value(row):
                return (row[group] if group else row)['dengeli']
            summary[name] = {b:ci([value(m)-value(c) for m,c in zip(rows, measures[b])])[:3]
                             for b in NAMES[:4] if b in measures}
        for k in ('kurtarilan','bozulan'):
            summary[k] = sum(row[k] for row in rows)
        rank = summary['ikiz']
        summary.update(n=7680, isabet=hits.tolist(),
                       gec=bool(np.all(hits>=6144) and rank[1]>.5 and rank[3]>=8))
        check(f'{index}.{label}', summary, report['ozet'][label])
        calc[label] = summary
        print(f"{index} {label:10} A→B {hits[0]}/7680, A korunur {hits[1]}/7680, "
              f"ikiz {rank[0]:.5f} [{rank[1]:.5f}, {rank[2]:.5f}], "
              f"aynı son {summary['ayni_son']['dengeli'][0]:.5f}, geçiş {summary['gec']}")
    for key in ('degisim','hata','dengeli','ikiz'):
        print(key,calc['ozgur'][key])
    for field in ('dengeli','ayni_son','yalniz_son_ayni','ayni_iki','son_farkli'):
        def metric(row):
            return (row if field=='dengeli' else row[field])['dengeli']
        for control in NAMES[:-1]:
            delta = [metric(l)-metric(r) for l,r in zip(measures['ozgur'],measures[control])]
            print(index, field, 'özgür eksi', control, ci(delta)[:3])
    print(index, 'Tüm kayıtlar tutarlı.')
    return calc['ozgur']['gec']

if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('python sayim.py CIKTI')
    result = [audit(Path(sys.argv[1]), j) for j in (3,4)]
    print('İki havuzda sayısal eşikler', all(result))
