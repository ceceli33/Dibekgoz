"""Bir panonun ileri geçişindeki @ çarp-topla sayılarını 84 ağ için çıkar."""
import argparse
import json

from env import net, np, p
import neuron


def block(m):
    # compose.forward: altı satırın üç çifti, ardından her çiftin h dalı.
    h = m['out'].shape[1]
    return 6 * 3 * (1 + h) * (2 * m['in'].size + m['out'].size)


def readout(paths, top):
    # compact.read: her merkez tüm yolların oyunu kullanır.
    return paths * (min(paths, top) if top else paths)


def cost(network):
    b, active, chosen, pair, m = network
    prior = (0, *active)
    rev10 = sum(block(b[j]) for j in prior)
    for j in prior:
        z = b[j]
        if float(z['vote']) > 0:
            rev10 += readout(3 * z['out'].shape[1] ** 2, int(z['top']))

    def merge(addons):
        return readout(8 * (len(prior) + len(addons)) + 1, 10) if addons else 0

    check = 27 * 24 + 24 * 2
    if chosen:
        rev10 += sum(block(b[j]) for j in (*prior, *chosen)) + merge(chosen)
    else:
        # REV10 öncülde durur. first, g için kökten ayrıca kanıt çıkarır.
        check += block(b[0])

    # expand aynı öncülü kullanır. joint.gather ve distilled yeniden çalışır.
    deep = sum(block(b[j]) for j in set((*prior, *pair))) + merge(pair)
    deep += block(m) + 66 * 40 + 40 * 3
    return dict(rev10=rev10, check=check, deep=deep)


def verify(network, row, data):
    """Eğitim panolarında gerçek @ boyutlarını izle. İki kapı kararını da sına."""
    from types import SimpleNamespace
    from unittest.mock import patch
    import compact

    products = []

    def mul(a, b):
        result = np.asarray(a) @ np.asarray(b)
        products.append(result.size * a.shape[-1])
        return result

    class Matrix(np.ndarray):
        def __matmul__(self, other):
            return mul(self, other)

        def __rmatmul__(self, other):
            return mul(other, self)

    def track(model):
        return {k: v.view(Matrix) if k in ('in', 'out', 'u', 'w') else v
                for k, v in model.items()}

    def mlp(d, width, outputs):
        return track(dict(mu=np.zeros(d), sd=np.ones(d), u=np.zeros((d, width)),
                          v=np.zeros(width), w=np.zeros((width, outputs)), b=np.zeros(outputs)))

    # Okuma çekirdeği compact.read içinde üretilir, ağırlıklarda bulunmaz.
    proxy = SimpleNamespace(**vars(np))
    proxy.subtract = lambda *a, **kw: np.subtract(*a, **kw).view(Matrix)
    b, active, chosen, pair, m = network
    blocks = {j: track(z) for j, z in b.items()}
    traced = (blocks, active, chosen, pair, track(m))
    g, h = mlp(27, 24, 2), mlp(66, 40, 3)
    x, q = data
    with patch.object(compact, 'np', proxy):
        first = neuron.brain10.predict(blocks, active, [chosen], x, q)[chosen]
        assert sum(products) == len(q) * row['rev10']
        for decision in (False, True):
            products.clear()
            g['b'][1] = 1 if decision else -1
            _, y, on, *_ = neuron.act(traced, g, h, x, q)
            np.testing.assert_array_equal(y, first)
            assert np.all(on == decision)
            assert sum(products) == (len(q) * (row['rev10'] + row['check'])
                                     + int(on.sum()) * row['deep'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dogrula', action='store_true', help=verify.__doc__)
    args = parser.parse_args()
    assert len(set(p.JOBS)) == len(p.JOBS) == 84
    if args.dogrula:
        data = p.world.training(p.data(), 73620410100, 9, .15)[:2]
    rows = {}
    for s in p.JOBS:
        network = net(s)
        rows[s] = cost(network)
        if args.dogrula:
            verify(network, rows[s], data)
    print(json.dumps(rows, allow_nan=False))


if __name__ == '__main__':
    main()
