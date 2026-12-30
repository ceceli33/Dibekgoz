"""REV2 • Aynı kararlarda duyu, bölünmemiş okuma ve yönlendirme kontrolleri."""
import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import route2
import trial2
from setup7 import gh, mind, n, net, np, p, stage


def check(j):
    trial2.verify(j)
    folder = stage(j)
    expected = {
        'out': {f'{t}_{s}.npz' for t in range(2) for s in p.JOBS},
        'banks': {f'{prefix}{k}.{ext}' for k in range(2701+10*j, 2705+10*j)
                  for prefix, ext in [('b','npz'), ('z','npy'), ('w','npy')]},
    }
    for sub, names in expected.items():
        manifest = p.read(folder / f'{sub}.json')
        if names != set(manifest):
            raise ValueError(f'Eksik veya fazla kayıt {sub}')
        for name, digest in manifest.items():
            if p.sha(folder / sub / name) != digest:
                raise ValueError(name)


def fixed_pair(v, xx, qq):
    blocks, active, _, pair, _ = v
    if len(pair) != 2:
        raise ValueError(pair)
    # joint.multi, öncülü ve ikilinin kanıtlarını aynı yeni pano ve sorgudan çıkarır.
    return n.brain10.joint.multi(blocks, active, [pair], xx, qq)[pair]


def worker(args):
    j, t, i = args
    folder = stage(j)
    router = route2.load(folder, 'router')
    g, _ = gh()
    models = {s: net(s) for s in p.JOBS if int(s[1:]) == i}
    records = {s: p.load(folder / 'out' / f'{t}_{s}.npz') for s in models}
    counts = Counter()
    for k, field in enumerate(range(11, 21)):
        data, ix = trial2.questions(j, t, i, field)
        np.testing.assert_array_equal(np.sort(ix), np.arange(256))
        for a in data:
            a.setflags(write=False)
        hist, e, c, q, opt, gold, _ = data
        h2, qq, _ = trial2.observed(j, t, i, field, ix)
        x = mind.context(hist, e, c, q)
        xx = mind.context(h2, e, c, q)
        for a in (x, xx, qq):
            a.setflags(write=False)

        # Tek ortak ağırlık kümesi. Aynı başlangıcın yedi soyunda bu aday özdeş.
        full, info = route2.calc(route2.weights, xx, qq, 0, True)
        def grade(y):
            return p.world.score(y, opt, gold)[ix]
        full_ok = p.ok(grade(full))
        for s, v in models.items():
            d = records[s]
            y, r, risk, first, f, _ = trial2.act(route2, v, g, router, x, q, xx, qq)
            orig = dict(pred=y[ix], route=r[ix], risk=risk[ix],
                        first=grade(first), main=grade(y))
            for key, a in orig.items():
                np.testing.assert_array_equal(a, d[key][k], strict=True,
                                              err_msg=f'{t} {s} {field} {key}')
            for key in ('pair', 'previous'):
                np.testing.assert_array_equal(d[key][k,:,0], gold[ix])

            # Ek kontroller yalnız sabitlenmiş kararları izler. H ve damıtılmış ağ yok.
            on = r >= 0
            pair_y = first.copy()
            keep = np.zeros_like(on)
            if on.any():
                pair_y[on] = fixed_pair(v, xx[on], qq[on])
                # Ayrı kontrol. Aynı kabul ağı bu kez bölünmemiş adayı değerlendirir.
                gap = abs(mind.angle(full[on]) - mind.angle(first[on]))
                inp = np.column_stack([info[on], gap, f[on]])
                keep[on] = n.logits(route2.accept, inp).argmax(1) == 1
            opened = on[ix]
            base = p.ok(orig['first'])
            hits = dict(first=base, previous=p.ok(d['previous'][k]), main=p.ok(orig['main']),
                        full=full_ok, full_g=np.where(opened, full_ok, base),
                        full_accept_g=np.where(keep[ix], full_ok, base),
                        pair_old_g=np.where(opened, p.ok(d['pair'][k]), base),
                        pair_new_g=p.ok(grade(pair_y)))
            counts.update(n=len(ix), awake=int(on.sum()))
            counts.update({key: int(hit.sum()) for key, hit in hits.items()})
    if len(models) != 7 or counts['n'] != 7*10*256:
        raise ValueError((t, i, counts))
    return t, i, counts


def summary(c):
    accuracy = {key: val/c['n'] for key, val in c.items() if key not in ('n', 'awake')}
    return dict(c, accuracy=accuracy)


def run(j):
    if j != 2:
        raise ValueError('Bu kontrol REV2 için hazırlandı.')
    check(j)
    pools = [Counter(), Counter()]
    starts = [Counter() for _ in range(12)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        for t, i, c in ex.map(worker, [(j,t,i) for t in range(2) for i in range(12)]):
            pools[t].update(c)
            starts[i].update(c)
    check(j)
    if any(c['n'] != 215040 for c in pools):
        raise ValueError(pools)
    total = Counter(pools[0])
    total.update(pools[1])
    # PLAN.md ile aynı eşleşme. Her başlangıcın iki havuzu ve yedi soyu birlikte.
    draws = np.random.default_rng(7060257).integers(0, 12, (20000, 12))
    diff = {}
    for a, b in [('pair_new_g','pair_old_g'), ('main','pair_new_g'),
                 ('main','full'), ('main','full_g'), ('main','full_accept_g'),
                 ('full_accept_g','full_g')]:
        delta = np.array([100*(c[a]-c[b])/c['n'] for c in starts])
        diff[a+'-'+b] = [float(delta.mean()), *np.percentile(delta[draws].mean(1),
                                                             [2.5, 97.5]).tolist()]
    return dict(revision=j, records_matched=True, A=summary(pools[0]), B=summary(pools[1]),
                all=summary(total), difference_pp=diff)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revision', type=int, choices=[2])
    print(json.dumps(run(parser.parse_args().revision), ensure_ascii=False, allow_nan=False, indent=2))
