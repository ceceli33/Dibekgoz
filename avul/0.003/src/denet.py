"""Öğreniciden bağımsız sentetik pano denetimi."""
import numpy as np
import genel
import panolar
import sayi


def _adet(f, seed, weights):
    n = 24000
    x, y = f(np.random.default_rng(seed), n)
    assert np.all(x[:, 0] == -1)
    a, b, c = (np.column_stack((x[:, 1:], y)).reshape(n, 4, 3) - 15).transpose(2, 0, 1)
    assert np.all((a > 0) & (b > 0) & (a+b <= 8) & (a != b))
    plus = c[:, :1] == a[:, :1] + b[:, :1]
    assert np.array_equal(c, np.where(plus, a+b, abs(a-b)))
    k = 10*np.maximum(a, b) + np.minimum(a, b)
    assert np.all(np.diff(np.sort(k, axis=1), axis=1) > 0)
    keys, i = np.unique(k[:, -1], return_inverse=True)
    freq = np.bincount(2*i + plus.ravel(), minlength=2*len(keys)).reshape(-1, 2)
    assert np.max(abs(freq[:, 0]/freq.sum(1)-.5)) < .05
    counts = np.bincount(y-15, minlength=9)[1:]
    assert np.max(abs(counts/n - weights/sum(weights))) < .012
    return set(keys.tolist()), set(k[:, :3].ravel().tolist()), counts.tolist()


def denetle():
    old, seen, regular = _adet(sayi.adet, 32071, np.ones(8))
    new, demos, extra = _adet(genel.adet, 32072, np.tile([1, 2], 4))
    assert len(old) == len(new) == 6 and not old & new
    assert old | new == seen == {10*a+b for a in range(2, 8) for b in range(1, a) if a+b <= 8}
    assert demos == new
    n = 4096
    bank = np.stack(np.indices((24, 32)), axis=-1) + 1
    hist, copied, shortcuts = [], [], []
    for split in (0, 1):
        for area in range(1, 9):
            seed = 320700 + 10*split + area
            x, z, ref, pos = panolar.render(np.random.default_rng(seed), bank, n, area, split)
            v, y = panolar.problem(np.random.default_rng(seed), n, area, split)
            assert np.array_equal(x[..., 0]-1, v) and np.array_equal(z[:, 0]-1, y)
            assert np.all(x[v == -1] == 0)
            styles = np.column_stack((x[..., 1], ref[..., 1], z[:, 1]))
            s = np.sort(styles, axis=1)
            assert not np.any((s[:, 1:] == s[:, :-1]) & (s[:, 1:] > 0))
            opts = ref[..., 0]-1
            assert np.all((opts >= 16) & (opts < 24) if area == 4 else (opts >= 0) & (opts < 16))
            assert np.all(np.diff(np.sort(opts, axis=1), axis=1) > 0)
            assert np.array_equal(opts[np.arange(n), pos], y)
            h = np.bincount(pos, minlength=4)
            assert np.max(abs(h/n-.25)) < .035
            hist.append(h)
            copied.append(round(float((v == y[:, None]).any(1).mean()), 4))
            if area in (7, 8):
                assert np.all(v[:, 1:11:2] != v[:, 11:])
                assert np.all(v[:, 2:11:2] != y[:, None])
                assert np.all(panolar.show(x, 0)[:, :11] == 0)
            if area == 4:
                a, b = v[:, -2:].T-15
                # Sabit tercih toplam, sonraki tercih mutlak fark.
                shortcuts.append(float(((y == a+b+15) | ~(opts == (a+b+15)[:, None]).any(1)).mean()))
    return dict(n=n*len(hist), sik=np.sum(hist, axis=0).tolist(), hedef_panoda=[copied[:8], copied[8:]],
                adet_1_8=regular, yeni_1_8=extra, orneksiz_adet=shortcuts)


if __name__ == '__main__':
    print(denetle())
