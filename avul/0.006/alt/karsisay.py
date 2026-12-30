"""AVUL 0.006 bağımsız hakemi. Sınavı ve resmî sayıcıyı çağırmadan kayıtları oku."""
import hashlib
import io
import json
import os
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parent
REV = os.environ.get('AVUL_REV', 'R1')
Q = D / REV / 'trial'
GROUPS = 'VUTNEFK'
JOBS = [f'{g}{i:02}' for g in GROUPS for i in range(12)]
BARS = np.array([90,90,90,90,80,80,85,80,85,80,90,85,80,80,80,80,85,80,80,75])
N = 2560


def check(condition, message):
    if not condition:
        raise ValueError(str(message))


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def verified(path, digest):
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == digest, path)
    return data


def answers(a, shape, name):
    check(a.shape == (*shape, 2) and a.dtype == np.int8 and a[..., 0].min() >= 0
          and a[..., 1].min() >= -1 and a.max() <= 3, name)
    return a[..., 0] == a[..., 1]


def inputs():
    lock = json.loads(verified(Q/'lock.json', read(Q/'seed.json')['lock']))
    check(sorted(lock['jobs']) == sorted(JOBS), 'Ağ listesi')
    files = lock['files']
    verified(Q.parent/'PLAN.md', files[f'alt/{REV}/PLAN.md'])
    banks = read(Q/'banks.json')
    first = 1701 + 10 * (int(REV[1:]) - 1)
    names = {f'{letter}{k}.{ext}' for k in range(first, first+4)
             for letter, ext in [('b', 'npz'), ('z', 'npy')]}
    check(set(banks) == names, 'Banka listesi')
    for name, digest in banks.items():
        raw = verified(Q/name, digest)
        if name.endswith('.npz'):
            with np.load(io.BytesIO(raw), allow_pickle=False) as bank:
                for key, length, pad in [('v',85,slice(12,None)), ('a',33,slice(12))]:
                    z = bank[key]
                    check(z.shape == (768,length,28) and z.dtype == np.uint8
                          and (z[:,:,pad] == 136).all(), name)
    base = D.parent/'project/avul'
    if not base.is_dir():
        base = D.parent
    ref = read(base/'0.004/kayit/kararlar.json')
    old = verified(D/'old.npz', files['alt/old.npz'])
    hits = []
    with np.load(io.BytesIO(old), allow_pickle=False) as data:
        check(set(data.files) == set('AB'), 'Eski havuzlar')
        for key in 'AB':
            a = data[key]
            check(hashlib.sha256(a.tobytes()).hexdigest() == ref[key]['ana'], 'Eski karar '+key)
            hits.append(answers(a, (12,10,256), key))
    return np.stack(hits)


def auc(risk, wrong):
    # Artan puan başına önceki doğrulara bir, eşit puanlı doğrulara yarım puan ver.
    _, order = np.unique(risk.ravel(), return_inverse=True)
    bad = np.bincount(order[wrong.ravel()], minlength=int(order.max())+1)
    good = np.bincount(order[~wrong.ravel()], minlength=len(bad))
    pairs = int(good.sum()) * int(bad.sum())
    return float(bad @ (2*good.cumsum()-good) / (2*pairs)) if pairs else None


def pass20(rows):
    # 20 alan, ardından 19. alandaki ilk yanlışlar ve bunlardan düzeltilenler.
    a = rows.sum(0)
    size = len(rows)*256
    return bool((100*a[:20] >= size*BARS).all()
                and 100*min(a[:10].sum(), a[10:20].sum()) >= 85*size*10
                and a[20] > 0 and 5*a[21] >= 4*a[20])


def ratio(x, y):
    return float(x/y) if y else None


def main():
    manifest = read(Q/'out.json')
    names = {f'{t}_{s}.npz' for t in range(2) for s in JOBS}
    check(names == set(manifest) == {p.name for p in (Q/'out').glob('*.npz')}, 'Sonuç listesi')
    old = inputs()
    pools, calls, risks, errors, switches = {}, [], [], [], []
    deltas = np.zeros((12,2), dtype=np.int64)
    for t, pool in enumerate('AB'):
        rows, keys_by_seed, totals = [], {}, dict.fromkeys(('main','first','heavy','pair','distill'), 0)
        fixed = spoiled = rand_num = 0
        for job in JOBS:
            i = int(job[1:])
            name = f'{t}_{job}.npz'
            raw = verified(Q/'out'/name, manifest[name])
            with np.load(io.BytesIO(raw), allow_pickle=False) as data:
                parts = {k:data[k] for k in totals}
                r, on, ix, which, start = (data[k] for k in ('risk','on','idx','which','start'))
            scores = {k:answers(v, (10,256), name) for k,v in parts.items()}
            keys = keys_by_seed.setdefault(i, parts["main"][...,0])
            check(all(np.array_equal(keys,v[...,0]) for v in parts.values())
                  and (keys[:,::2] != keys[:,1::2]).all(), name)
            check(r.shape == on.shape == ix.shape == which.shape == (10,256)
                  and np.isfinite(r).all() and on.dtype == bool and np.array_equal(on,r>0)
                  and ix.dtype.kind in 'iu' and ix.min() >= 0 and ix.max() <= 2
                  and np.array_equal(which,np.where(on,ix,0)), name)
            candidates = [parts[k][...,1] for k in ('first','pair','distill')]
            check(np.array_equal(parts['heavy'][...,1], np.choose(ix,candidates))
                  and np.array_equal(parts['main'][...,1], np.choose(which,candidates)), name)
            initial = ~answers(start, (1,256), name)[0]
            check(np.array_equal(start[0,:,0], keys[8]), name)
            y, f, h = (scores[k] for k in ('main','first','heavy'))
            rows.append([*old[t,i].sum(1), *y.sum(1), initial.sum(), (initial & y[8]).sum()])
            for key,v in scores.items():
                totals[key] += int(v.sum())
            fixed += int((~f & y).sum())
            spoiled += int((f & ~y).sum())
            k = int(on.sum())
            calls.append(k)
            risks.append(r)
            errors.append(~f)
            switches.append(on)
            # Rastgele açmanın tam beklentisi. Tamsayı paylar, ortak payda 2560.
            num = int((N-k)*f.sum() + k*h.sum())
            rand_num += num
            deltas[i] += [N*(y.sum()-f.sum()), N*y.sum()-num]
        a = np.asarray(rows)
        failed = [s for s,row in zip(JOBS,a) if not pass20(row[None,:])]
        groups = [g for g,block in zip(GROUPS,np.split(a,7)) if pass20(block)]
        e, w = map(np.stack,(errors[-84:], switches[-84:]))
        repair = [v/u for u,v in a[:,20:] if u]
        pools[pool] = dict(individuals=84-len(failed), failed=failed, groups=groups,
            field_min=a[:,:20].min(0).tolist(),
            half_min=[int(a[:,j:j+10].sum(1).min()) for j in (0,10)],
            repair_min=float(min(repair)) if len(repair)==84 else None,
            old_correct=int(old[t].sum()), **totals, random=rand_num/N,
            fixed=fixed, spoiled=spoiled, opened=int(w.sum()),
            err_on=ratio(e[w].sum(),w.sum()), err_off=ratio(e[~w].sum(),(~w).sum()))
    risk, error, on = map(np.stack,(risks,errors,switches))
    n, opened = on.size, sum(calls)
    auroc = auc(risk,error)
    err_on = ratio(error[on].sum(),opened)
    err_off = ratio(error[~on].sum(),n-opened)
    draws = np.random.default_rng(606308817).integers(0,12,(20000,12))
    dif = deltas.sum(0)*100/(N*n)
    ci = np.percentile(deltas[draws].sum(1)*100/(N*n), [2.5,97.5], axis=0)
    both = list(pools.values())
    loss = sum(p['heavy']-p['main'] for p in both)
    old_ok = all(p['individuals']==84 and len(p['groups'])==7 for p in both)
    new = [auroc is not None and auroc >= .70,
           None not in (err_on,err_off) and err_on >= 2*err_off and all(
               None not in (p['err_on'],p['err_off']) and p['err_on']>p['err_off'] for p in both),
           min(calls)>0 and max(calls)<N and 5*n<=100*opened<=60*n,
           all(p['fixed']>p['spoiled'] for p in both) and ci[0,0]>0,
           dif[1]>0 and ci[0,1]>0 and 100*loss<=n and 100*opened<=60*n]
    return dict(revision=REV, files=len(manifest), old_exact=old.size, packets_28=True,
        pools=pools, decisions=n, auroc=auroc, err_on=err_on, err_off=err_off,
        opened=opened, min_calls=min(calls), max_calls=max(calls), reduction=1-opened/n,
        heavy_loss_pp=100*loss/n, diff_pp=dict(zip(('rev10','random'),dif.tolist())),
        ci95_pp=dict(rev10=ci[:,0].tolist(), random=ci[:,1].tolist()),
        old_pass=old_ok, new_pass=list(map(bool,new)), passed=old_ok and all(new))


if __name__ == '__main__':
    print(json.dumps(main(), ensure_ascii=False, allow_nan=False))
