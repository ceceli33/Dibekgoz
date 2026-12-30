"""AVUL 0.007 kayıtlarını sınav veya ana sayım kodunu yüklemeden denetle."""
import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
HOME = ROOT.parent
GROUPS = 'VUTNEFK'
IDS = [f'{g}{i:02d}' for g in GROUPS for i in range(12)]
BARS = np.array([90,90,90,90,80,80,85,80,85,80,90,85,80,80,80,80,85,80,80,75])
N = 2560


def require(valid, msg):
    if not valid:
        raise ValueError(str(msg))


def read(path):
    return json.loads(path.read_bytes())


def verified(file, digest):
    raw = file.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, file)
    return raw


def answers(a, shape, name):
    require(a.shape == (*shape, 2) and a.dtype == np.int8 and a[...,0].min() >= 0
            and a[...,1].min() >= -1 and a.max() <= 3, name)
    return a[...,0] == a[...,1]


def inputs(folder, rev):
    lock = json.loads(verified(folder/'lock.json', read(folder/'seed.json')['lock']))
    verified(ROOT/'PLAN.md', lock['seven/PLAN.md'])
    addresses = read(folder/'banks.json')
    names = {pat.format(i) for i in range(2701+10*rev, 2705+10*rev)
             for pat in (('b{}.npz', 'z{}.npy','w{}.npy') if rev>=2 else ('b{}.npz','z{}.npy'))}
    require(set(addresses) == names, 'Bankalar')
    for name, digest in addresses.items():
        data = verified(folder/'banks'/name, digest)
        if name.endswith('.npy'):
            continue
        with np.load(io.BytesIO(data), allow_pickle=False) as bank:
            for k, length, pad in [('v',85,slice(12,None)), ('a',33,slice(12))]:
                a = bank[k]
                require(a.shape == (768,length,28) and a.dtype == np.uint8
                        and (a[...,pad] == 136).all(), name)
    base = HOME/'project/avul'
    if not base.is_dir():
        base = HOME
    hashes = read(base/'0.004/kayit/kararlar.json')
    old = []
    for name in ['alt/old.npz', 'clean/base/old.npz']:
        with np.load(io.BytesIO(verified(HOME/name, lock[name])), allow_pickle=False) as ref:
            for k in 'AB':
                a = ref[k]
                require(hashlib.sha256(a.tobytes()).hexdigest() == hashes[k]['ana'], name+k)
                old.append(answers(a, (12,10,256), name))
    return np.stack(old[:2])


def passes(block):
    c = block.sum(0)
    size = len(block)*256
    return bool((c[:20]*100 >= BARS*size).all() and
                min(c[:10].sum(), c[10:20].sum())*100 >= size*850 and
                c[20] > 0 and c[21]*5 >= c[20]*4)


def inspect(d, gold, old, name):
    arms = ('main','first','previous','pair','heavy','alt0','alt1','mix')
    hit, ans = {}, {}
    for k in arms + ('blind','start'):
        a = d[k]
        cols = {'blind':[6,7,9], 'start':[8]}.get(k, list(range(10)))
        hit[k] = answers(a, (len(cols),256), name+k)
        require(np.array_equal(a[...,0],gold[cols]), name+k)
        ans[k] = a[...,1]
    require((gold[:,::2] != gold[:,1::2]).all(), name)
    require((ans['blind'][:,::2] == ans['blind'][:,1::2]).all(), name)
    r, risk, usage = d['route'], d['risk'], d['usage']
    for routes, n in ((r,10), (d['start_route'],1)):
        require(routes.shape == (n,256) and routes.dtype.kind == 'i'
                and routes.min() >= -1 and routes.max() <= 1, name)
    on = r != -1
    require(risk.shape == r.shape and np.isfinite(risk).all()
            and np.array_equal(on,risk>0), name)
    require(usage.shape == (10,3) and usage.dtype.kind in 'iu' and usage.min() >= 0, name)
    pred = d['pred']
    require(pred.shape == (10,256,2) and np.isfinite(pred).all(), name)
    # Yalnız doğru sayısını değil seçilen cevapların kendisini karşılaştır.
    require(np.array_equal(ans['main'], np.choose(r+1,[ans['first'],ans['alt0'],ans['alt1']])), name)
    require(np.array_equal(ans['main'][on],ans['heavy'][on]), name)
    for k in ('mix','previous'):
        require(np.array_equal(ans[k][~on],ans['first'][~on]), name+k)
    for k, mask in [('heavy',np.ones_like(on)), ('mix',on)]:
        require(((ans[k]==ans['alt0']) | (ans[k]==ans['alt1']))[mask].all(), name+k)
    main, first, initial = hit['main'], hit['first'], ~hit['start'][0]
    row = np.r_[old.sum(1), main.sum(1), initial.sum(), (initial & main[8]).sum()]
    n = int(on.sum())
    left, right = hit['alt0'] & on, hit['alt1'] & on
    closed = int(first[~on].sum())
    # Her alan içinde eşlemesiz rastgele atamanın tam beklentisi.
    num = (left.sum(1)*(r==0).sum(1) + right.sum(1)*(r==1).sum(1))
    totals = {k:int(hit[k].sum()) for k in ('main','first','previous','pair','heavy','mix','blind')}
    totals.update(left=closed+int(left.sum()), right=closed+int(right.sum()),
                  all_left=int(hit['alt0'].sum()), all_right=int(hit['alt1'].sum()),
                  rand=closed+float((num/on.sum(1).clip(min=1)).sum()),
                  expected=((N-n)*totals['first']+n*totals['heavy'])/N,
                  awake=n, second=int((r==1).sum()), early=int((on & ~first).sum()),
                  fix=int((main & ~first).sum()), harm=int((first & ~main).sum()),
                  hidden=int(main[2:].sum()-hit['previous'][2:].sum()),
                  cue=int(main[[6,7,9]].sum()), ok=int(passes(row[None,:])))
    return row, totals, risk, ~first, usage.sum(0)


def auc(risk, error):
    # Eşit puanlara yarım pay. Puan gruplarını artan sırada biriktir.
    ix = np.unique(risk.ravel(), return_inverse=True)[1].ravel()
    bad = np.bincount(ix[error.ravel()], minlength=ix.max()+1)
    good = np.bincount(ix[~error.ravel()], minlength=ix.max()+1)
    pairs = int(good.sum())*int(bad.sum())
    return float(bad @ (2*good.cumsum()-good)/(2*pairs)) if pairs else None


def main(rev):
    folder = ROOT/f'R{rev}'
    manifest = read(folder/'out.json')
    names = {f'{t}_{s}.npz' for t in range(2) for s in IDS}
    require(set(manifest) == names == {f.name for f in (folder/'out').glob('*.npz')}, '168 kayıt gerekli')
    old = inputs(folder, rev)
    entries, risks, errors, usage, failed, groups = [], [], [], [], [], []
    for t in range(2):
        fields, keys = [], {}
        for s in IDS:
            i = int(s[1:])
            name = f'{t}_{s}.npz'
            raw = verified(folder/'out'/name, manifest[name])
            with np.load(io.BytesIO(raw), allow_pickle=False) as d:
                gold = keys.setdefault(i,d['main'][...,0])
                row, stats, risk, error, counts = inspect(d,gold,old[t,i],name)
            entries.append(stats)
            fields.append(row)
            risks.append(risk)
            errors.append(error)
            usage.append(counts)
            if not stats['ok']:
                failed.append([t,s,row[10:].tolist()])
        for g, block in zip(GROUPS,np.split(np.stack(fields),7)):
            if not passes(block):
                groups.append([t,g])
    data = {k:np.array([row[k] for row in entries]).reshape(2,7,12) for k in entries[0]}
    def summary(t):
        stats = {k:v[t].sum().item() for k,v in data.items()}
        n = N*data['main'][t].size
        w, e = stats['awake'], stats['early']
        stats.update(n=n, accuracy=stats['main']/n, opened=w/n, rshare=stats['second']/w if w else None,
                     at_risk=e/w if w else None, at_rest=(n-stats['first']-e)/(n-w) if w<n else None)
        return stats
    a, b, z = summary(0), summary(1), summary(slice(None))
    # Aynı başlangıca ait iki havuz ve yedi soy her tekrarda birlikte kalır.
    draws = np.random.default_rng(7060257).integers(0,12,(20000,12))
    weights = np.stack([(draws==i).sum(1) for i in range(12)],axis=1)
    diff = {}
    for k in ('first','previous','pair','left','right','rand','mix','expected','heavy','all_left','all_right'):
        v = (data['main']-data[k]).sum((0,1))*100/z['n']
        diff[k] = [float(v.sum()), *np.quantile((weights*v).sum(1),[.025,.975]).tolist()]
    def beats(k):
        return min(a['main']-a[k],b['main']-b[k],diff[k][1]) > 0
    u = auc(np.stack(risks),np.stack(errors))
    w = data['awake']
    valid = w.min()>0 and w.max()<N
    old5 = [u is not None and u>=.70,
            valid and z['at_risk']>=2*z['at_rest'] and all(x['at_risk']>x['at_rest'] for x in (a,b)),
            valid and .05<=z['opened']<=.60, beats('first'),
            diff['expected'][1]>0 and 100*(z['heavy']-z['main'])<=z['n'] and z['opened']<=.60]
    gain = (data['main']-data['previous']).sum(0)
    improved = int((gain>0).sum())
    prev_est = 2*z['awake']
    new5 = [all(x['rshare'] is not None and .05<=x['rshare']<=.95 for x in (a,b)),
            beats('previous') and beats('pair') and prev_est>0 and z['awake']*100<=55*prev_est,
            beats('left') and beats('right'), beats('rand') and beats('mix'),
            improved>=76 and z['hidden']*100>=168*2048]
    return dict(revision=rev, files=len(entries), old_exact=old.size, A=a, B=b, all=z,
                auc=u, difference=diff, failed=failed, groups=groups, old5=list(map(bool,old5)),
                new5=list(map(bool,new5)), improved=improved, hidden_pp=z['hidden']*100/(168*2048),
                gain_by_id=dict(zip(IDS,gain.ravel().tolist())), intermediate=np.sum(usage,0).tolist(),
                previous_expansions_estimate=prev_est, previous_expansions_measured=False,
                note='0.006 için son sorulardaki ek değerlendirme sayısı mevcut G açılışlarının iki katı olarak tahmin edildi. Fiilî çağrı ve çalışma sırası ayrıca denetlenmelidir.',
                passed=not failed and not groups and all(old5+new5))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revision', type=int)
    try:
        print(json.dumps(main(parser.parse_args().revision), ensure_ascii=False, allow_nan=False))
    except (ValueError,OSError,KeyError) as exc:
        print(json.dumps(dict(error=str(exc),passed=False), ensure_ascii=False))
        raise SystemExit(1)
