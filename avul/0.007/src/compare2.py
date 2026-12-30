"""İki sürümün canlı son çıkarımlarını ayrı çalıştırır, ek görüşleri çağrı yerinde sayar."""
import sys
sys.dont_write_bytecode = True

import argparse
import importlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from time import process_time_ns
from unittest.mock import patch

import trial2 as exam7
from setup7 import gh, mind, n, net, np, p, stage


def same(a, b, name):
    np.testing.assert_array_equal(a, b, strict=True, err_msg=name)


def replay(route, v, g, h, m, x, q, xx2, qq2, counts):
    # G açılışından veya H'nin seçtiği yanıttan bir çağrı sayısı türetme.
    # Her iki eski uzmanı kendi gerçek girişinde gözle.
    seen = {}
    joint = n.brain10.joint
    gather, distilled = joint.gather, n.distilled
    choose, expert = route.choose, route.expert

    def observe(key, xx, qq):
        if key in seen or not len(xx):
            raise ValueError(f'Yinelenen veya boş çağrı {key}')
        seen[key] = xx, qq
        counts[key] += len(xx)
        counts[key + '_parti'] += 1

    def pair(blocks, xx, qq):
        observe('ikili6', xx, qq)
        return gather(blocks, xx, qq)

    def dist(weights, xx, qq):
        observe('damitilmis6', xx, qq)
        return distilled(weights, xx, qq)

    def decide(weights, xx, qq, *args):
        observe('yonlendirici7', xx, qq)
        result = choose(weights, xx, qq, *args)
        if result.shape != (len(xx),) or not np.isin(result, (0, 1)).all():
            raise ValueError('Geçersiz yol')
        seen['secim'] = result.copy()
        return result

    def invoke(side, weights, xx, qq, *args):
        if 'secim' not in seen or side not in (0, 1):
            raise ValueError('Seçimsiz veya geçersiz uzman çağrısı')
        observe(f'uzman7_{side}', xx, qq)
        return expert(side, weights, xx, qq, *args)

    with patch.object(joint, 'gather', pair), patch.object(n, 'distilled', dist):
        t = process_time_ns()
        old, first, on, risk, _, f, b = n.act(v, g, h, x, q)
        counts['cpu6_ns'] += process_time_ns() - t
    with patch.object(route, 'choose', decide), patch.object(route, 'expert', invoke):
        t = process_time_ns()
        new, paths, r, y, features, prior = exam7.act(route, v, g, m, x, q, xx2, qq2)
        counts['cpu7_ns'] += process_time_ns() - t
    for a, ref, key in [(y, first, 'ilk'), (r, risk, 'risk'), (features, f, 'özellik'),
                        (prior, b, 'öncül'), (paths >= 0, on, 'G')]:
        same(a, ref, key)
    if on.any():
        same(paths[on], seen['secim'].astype(paths.dtype), 'seçim')
    for key, mask in [('ikili6', on), ('damitilmis6', on), ('yonlendirici7', on),
                      ('uzman7_0', paths == 0), ('uzman7_1', paths == 1)]:
        if (key in seen) != mask.any():
            raise ValueError(f'Eksik veya gereksiz çağrı {key}')
        if key in seen:
            xx, qq = seen[key]
            same(xx, (x if key in ('ikili6','damitilmis6') else xx2)[mask], key + ' pano')
            same(qq, (q if key in ('ikili6','damitilmis6') else qq2)[mask], key + ' sorgu')
    counts['satir'] += len(x)
    counts['acik'] += int(on.sum())
    return old, new, first, paths, risk


def worker(args):
    j, t, i = args
    folder = stage(j)
    route = importlib.import_module(f'route{j}')
    m = route.load(folder, 'router')
    g, h = gh()
    models = {s: net(s) for s in p.JOBS if int(s[1:]) == i}
    records = {s: p.load(folder / 'out' / f'{t}_{s}.npz') for s in models}
    counts = Counter(kayit=len(records))
    for field in range(11, 21):
        data, ix = exam7.questions(j, t, i, field)
        for a in data:
            a.setflags(write=False)
        hist, e, c, q, opt, gold, _ = data
        x = mind.context(hist, e, c, q)
        x.setflags(write=False)
        h2,qq2,_=exam7.observed(j,t,i,field,ix)
        xx2=mind.context(h2,e,c,q)
        same(np.sort(ix), np.arange(256), 'soru sırası')
        for s, v in models.items():
            try:
                old, new, first, paths, risk = replay(route, v, g, h, m, x, q, xx2, qq2, counts)
                scores = dict(previous=p.world.score(old, opt, gold),
                              main=p.world.score(new, opt, gold),
                              first=p.world.score(first, opt, gold))
                for key, a in dict(scores, pred=new, route=paths, risk=risk).items():
                    same(a[ix], records[s][key][field - 11], key)
                counts['dogru6'] += int(p.ok(scores['previous']).sum())
                counts['dogru7'] += int(p.ok(scores['main']).sum())
            except Exception as exc:
                raise RuntimeError(f'R{j} havuz {t} ağ {s} alan {field}') from exc
    return t, counts


def summary(c):
    old = c['ikili6'] + c['damitilmis6']
    new = c['uzman7_0'] + c['uzman7_1']
    if not old or new != c['acik'] or c['satir'] != c['kayit'] * 2560:
        raise ValueError(c)
    return dict(c, ek6=old, ek7=new, azalma_yuzde=100 * (old-new) / old,
                en_az_yuzde45=(100*new <= 55*old))


def run(j):
    if not __debug__:
        raise RuntimeError('Kilit doğrulaması için Python -O kullanmayın.')
    folder = stage(j)
    exam7.verify(j)
    outputs = p.read(folder / 'out.json')
    banks = p.read(folder / 'banks.json')
    names = {f'{t}_{s}.npz' for t in range(2) for s in p.JOBS}
    if len(names) != 168 or names != set(outputs):
        raise ValueError('168 farklı sınav kaydı bekleniyor')
    for k in range(2701 + 10*j, 2705 + 10*j):
        if f'z{k}.npy' not in banks:
            raise ValueError(f'Eksik banka {k}')
    for sub, manifest in [('banks', banks), ('out', outputs)]:
        for name, digest in manifest.items():
            if p.sha(folder / sub / name) != digest:
                raise ValueError(name)
    sums = [Counter(), Counter()]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for t, c in pool.map(worker, [(j, t, i) for t in range(2) for i in range(12)]):
            sums[t].update(c)
    exam7.verify(j)
    if any(c['kayit'] != 84 or c['satir'] != 215040 for c in sums):
        raise ValueError(sums)
    return dict(revizyon=j, kayit_eslesmesi=True, A=summary(sums[0]), B=summary(sums[1]),
                all=summary(sums[0] + sums[1]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revizyon', type=int)
    print(json.dumps(run(parser.parse_args().revizyon), ensure_ascii=False, indent=2))
