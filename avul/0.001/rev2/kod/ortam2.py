"""01A REV2. Yalnız ortam ve puanlama için. WAV okunmaz ve eğitim yapılmaz."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import numpy as np

DATA = Path(__file__).resolve().parents[2] / "bilsem" / "veri"
DIG = np.array([1, 2, 4, 7])
BASE = 310001
BLOCKS = np.array([[0, 1], [1, 0], [0, 0], [1, 1]])
SP = list(combinations(range(6), 2)) + [(0, 1), (2, 3), (4, 5)]
PAIRS = list(combinations(range(4), 2))
KEYS = [(c, d) for c in PAIRS if 0 in c for d in PAIRS]
PERM = np.random.default_rng(BASE - 1).permutation(len(KEYS))


def _split(i):
    if i not in range(36):
        raise ValueError("Koşu indeksi 0–35 olmalı")
    c, d = KEYS[PERM[i // 2]]

    def teams(pair):
        a = np.array([[k for k in range(4) if k not in pair], list(pair)])
        return a[::-1] if i % 2 else a

    return teams(c), teams(d), SP[i // 2]


@lru_cache(maxsize=1)
def _images():
    # Mutlak indisler, .tra ve arkasına eklenen .tes satırları içindir.
    def labels(ext):
        return np.load(DATA / ("etiket_" + ext + ".npy")).astype(int)
    train, test = labels("tra"), labels("tes")
    images = []
    for label in DIG:
        ix = np.flatnonzero(train == label)
        reserved = np.arange(len(ix)) % 5 == 0
        pools = (ix[~reserved], ix[reserved], len(train) + np.flatnonzero(test == label))
        assert all(len(pool) for pool in pools)
        images.append(pools)
    return images, np.r_[train, test]


def prepare(i, train_only=False):
    """Aynı koşunun tüm kollarında yalnız idx80 veya idx seçimi değişir."""
    i = int(i)
    colors, digits, held = _split(i)
    known = np.array([s for s in range(6) if s not in held])
    rng = np.random.default_rng(BASE + i)
    sym = rng.permutation(4)
    images, labels = _images()
    meta = dict(seed=BASE + i, speakers=list(held), color=colors.tolist(),
                digit=digits.tolist(), sym=sym.tolist())

    def boards(gen, bids, level, sound, exam):
        n = len(bids)
        cc = colors[BLOCKS[bids, 0]]
        dd = digits[BLOCKS[bids, 1]]
        order = gen.random((n, 4)).argsort(axis=1)
        row = np.arange(n)[:, None]
        c, d = cc[row, order // 2], dd[row, order % 2]
        u = gen.random((n, 4))
        im = np.empty_like(d)
        for k in range(4):
            pool = images[k][level]
            mask = d == k
            im[mask] = pool[(u[mask] * len(pool)).astype(int)]
        assert np.array_equal(labels[im], DIG[d])
        # Kişi ve kayıt numarası hedeften önce atanır. Yeni seslerde, kişi ve
        # sıra numarasının bütün birleşimleri tam eşit sayıda pano alır.
        if sound == 0:
            sp = known[gen.integers(4, size=n)]
            idx = 20 + gen.integers(25, size=n)
            idx80 = 20 + (idx - 20) // 5
        else:
            v = gen.permutation(n) % 40
            sp = known[v // 10] if sound == 1 else np.asarray(held)[(v // 10) % 2]
            idx = idx80 = 10 + v % 10
        chosen = np.tile(np.arange(4), n) if exam else gen.integers(4, size=n)
        j = np.repeat(np.arange(n), 4 if exam else 1)
        istek_d = dd[j, chosen % 2]
        goal = (order[j] == chosen[:, None]).argmax(axis=1)
        word = sym[cc[j, chosen // 2]]
        return dict(c=c[j], im=im[j], d=d[j], word=word, istek_d=istek_d, goal=goal,
                    sp=sp[j], idx=idx[j], idx80=idx80[j], blk=bids[j])

    bids = np.r_[rng.integers(2, size=38400), rng.integers(3, size=38400)]
    tr = boards(rng, bids, 0, 0, False)
    assert not (np.isin(tr["c"], colors[1]) & np.isin(tr["d"], digits[1])).any()
    assert not np.isin(tr["sp"], held).any()
    assert train_only
    return tr, None, meta
