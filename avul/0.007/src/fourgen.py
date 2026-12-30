"""Dört girdili kapalı sınav. Öğrenci yalnız x ve q görür."""
from functools import lru_cache
from itertools import permutations, product

import numpy as np


def _distance(a, b):
    return np.abs(a - b)


_OPS = (np.add, _distance, np.minimum, np.maximum)


@lru_cache(maxsize=1)
def _family():
    # En büyük ara değer 48. Çıktı tablosunda aralık dışı değerler de saklanır.
    rows = np.array(list(product(range(1, 13), repeat=4)), dtype=np.int8)
    columns = []
    for tree in (0, 1):
        for i, j, k, l in permutations(range(4)):
            # Dört işlem de değişmeli. Dengeli ağaçta iki kol da yer değiştirebilir.
            if i > j or (tree == 0 and (k > l or i > k)):
                continue
            a, b, c, d = rows[:, [i, j, k, l]].T
            for f, h, t in product(_OPS, repeat=3):
                ab = f(a, b)
                columns.append(t(ab, h(c, d)) if tree == 0 else t(h(ab, c), d))
        if tree == 0:
            split = len(columns)
    # Bir girdiyi atarak elde edilen dört sırasız üçlüye çakışmasız kod ver.
    ix = np.arange(4)[None, :] != np.arange(4)[:, None]
    triples = rows[:, np.nonzero(ix)[1].reshape(4, 3)]
    tags = np.sort(triples, axis=-1) @ np.array([1, 13, 169], dtype=np.int16)
    return rows, np.stack(columns, axis=1), split, tags


def _panels(rng, group):
    rows, table, split, tags = _family()
    codes = rng.integers(np.where(group == 0, 0, split),
                         np.where(group == 0, split, table.shape[1]))
    panels = np.empty((len(group), 7, 5), dtype=np.int8)
    left, right = np.triu_indices(7, k=1)
    for code in np.unique(codes):
        pending = np.flatnonzero(codes == code)
        column = table[:, code]
        pool = np.flatnonzero((column >= 1) & (column <= 12))
        for _ in range(128):
            # Toplamı 12 olan dar havuzlarda bütün panoyu reddetmek pahalı.
            count = max(6, len(pending) * 2)
            if len(pool) < 1000:
                ids = np.empty((count, 7), int)
                for row in ids:
                    used = np.zeros(13**3, bool)
                    for j in range(7):
                        free = pool[~used[tags[pool]].any(axis=1)]
                        if not len(free):
                            row[j:] = row[0]  # Çakışma filtresi bu panoyu eler.
                            break
                        row[j] = rng.choice(free)
                        used[tags[row[j]]] = True
            else:
                ids = rng.choice(pool, size=(count, 7))
            sig = tags[ids]
            clash = (sig[:, left, :, None] == sig[:, right, None, :]).any((1, 2, 3))
            ids = ids[~clash]
            if not len(ids):
                continue
            # Seçeneklere bakmadan iki ağacı birlikte denetle. Bütün uyumlu
            # kurallar soruda aynı sonucu vermeli, aralık dışı tahminler dahil.
            values = table[ids]
            shown = values[:, :, code]
            fits = (values[:, :6] == shown[:, :6, None]).all(axis=1)
            certain = ~(fits & (values[:, 6] != shown[:, 6, None])).any(axis=1)
            take = np.flatnonzero(certain)[:len(pending)]
            dest = pending[:len(take)]
            panels[dest, :, :4] = rows[ids[take]]
            panels[dest, :, 4] = shown[take]
            pending = pending[len(take):]
            if not len(pending):
                break
        if len(pending):
            raise RuntimeError(f"Tek yanıtlı pano üretilemedi, kural {code}")
    return panels


def make(bank, seed, n=512):
    """(x, q, target, opts, gold, group). Son dört dizi yalnız değerlendirme içindir."""
    if bank.shape != (2, 12, 128, 2) or n < 2 or n % 2:
        raise ValueError("Banka (2,12,128,2) olmalı ve n pozitif çift olmalı.")
    rng = np.random.default_rng(seed)
    # Dörtlük bloklarda ağaç ve duyu yönünün Kartezyen çarpımı.
    slot = rng.permutation(n)
    group = slot % 2
    src = group ^ ((slot // 2) % 2)
    dst = 1 - src
    panels = _panels(rng, group)
    correct = panels[:, 6, 4]
    rand = rng.random((n, 12))
    rand[np.arange(n), correct - 1] = 2.
    candidates = np.column_stack((correct, rand.argsort(1)[:, :3] + 1))
    order = rng.random((n, 4)).argsort(1)
    choices = np.take_along_axis(candidates, order, axis=1)
    gold = (order == 0).argmax(1)
    # Her panoda 30 örnek, 4 soru ve 4 seçenek için farklı kayıt dizinleri.
    idx = rng.random((n, bank.shape[2])).argsort(1)
    x = bank[src[:, None, None], panels[:, :6] - 1, idx[:, :30].reshape(n, 6, 5)]
    q = bank[dst[:, None], panels[:, 6, :4] - 1, idx[:, 30:34]]
    opts = bank[dst[:, None], choices - 1, idx[:, 34:38]]
    target = opts[np.arange(n), gold]
    return x.reshape(n, 6, 10), q.reshape(n, 8), target, opts, gold, group
