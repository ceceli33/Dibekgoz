"""Yalnız dış ölçümde kullanılan saklı çift ve tek gösterim denetimi."""
import numpy as np
import ortam


def gen(b, seed, n=256):
    """Alan 7'nin son örneğini, sorusunu ve şıklarını aynen korur."""
    x, c, key, _ = ortam.test(b, 7, seed, n)
    x[:, :12] = 0
    return x, c, key


def check():
    """Sentetik gözlemlerdeki her görünür üçlünün ilk iki hücresini ve soruyu tara."""
    from dunya42 import train
    m, v, j = np.indices((2, 12, 32))
    b = np.stack([v + 1, m, j], axis=-1).astype('f')
    hidden = {tuple(sorted(pair)) for pair in ortam.SAKLI.tolist()}
    opened = {tuple(sorted(pair)) for pair in ortam.ACIK.tolist()}
    assert len(hidden) == 6 and hidden.isdisjoint(opened)

    def pairs(p):
        return set(map(tuple, np.unique(np.sort(p.reshape(-1, 2), axis=1), axis=0).tolist()))

    x, c, key = gen(b, 4207)
    base, choices, answers, _ = ortam.test(b, 7, 4207)
    assert not x[:, :12].any() and np.array_equal(x[:, 12:], base[:, 12:])
    assert np.array_equal(c, choices) and np.array_equal(key, answers)
    assert pairs(x[:, 15:, 0]) == hidden and pairs(x[:, 12:14, 0]) <= opened
    assert (x[:, 12:15, 0] > 0).all() and (x[:, 12, 1] != x[:, 15, 1]).all()

    counts = {}
    for kind in (0, 1, 2):
        data, _ = train(b, 4207 + kind, kind)
        p = np.stack([data[:, ::3, 0], data[:, 1::3, 0]], axis=-1)
        assert np.array_equal(p[:, :, 0] == 0, p[:, :, 1] == 0)
        assert (p[:, -1] > 0).all()
        visible = p[p[:, :, 0] > 0]
        seen = pairs(visible)
        assert hidden.isdisjoint(seen) and seen == opened, kind
        counts[kind] = len(visible)
    return counts


if __name__ == '__main__':
    print(check())
