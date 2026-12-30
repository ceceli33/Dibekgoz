"""Dört girdide, aynı simetrik hücreleri üç kez kullanan çıkarım."""
from itertools import combinations

import numpy as np

try:
    import compose
except ModuleNotFoundError:  # setup7 olmadan tek başına içe aktarma
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path

    _src = Path(__file__).resolve().parents[1] / 'project/avul/0.005/src'
    _spec = spec_from_file_location('compose', _src / 'compose.py')
    compose = module_from_spec(_spec)
    _spec.loader.exec_module(compose)


_PAIRS = np.array(list(combinations(range(4), 2)))
_REST = np.array([[i for i in range(4) if i not in pair] for pair in _PAIRS])


def _join(model, left, right):
    a, b = np.broadcast_arrays(left, right)
    values = compose.layer(model, compose.raw(a, b))[0]
    return values.reshape(*a.shape, -1)


def _paths(model, rows):
    """Her satırda 15 ağaç ve her ağaçta H³ yol. Ara değerler süreklidir."""
    i, j = _PAIRS.T
    pairs = _join(model, rows[:, i], rows[:, j])
    # Sözlük sırasındaki altı çiftin ters sırası, her çiftin tümleyenidir.
    left, right = np.split(pairs, 2, axis=1)
    balanced = _join(model, left[:, :, :, None], right[:, ::-1, None, :])

    # İlk çiftin dışında kalan iki girdi, iki farklı sırayla eklenebilir.
    rest = rows[:, _REST]
    middle = _join(model, pairs[:, :, None, :], rest[..., None])
    chain = _join(model, middle, rest[:, :, ::-1, None, None])
    return np.concatenate((balanced.reshape(len(rows), -1),
                           chain.reshape(len(rows), -1)), axis=1)


def _nearest(centres, values):
    return np.abs(values[..., None] - centres).argmin(axis=-1)


def _vote(model, x, q):
    knots, z = model['knots'], model['z']
    shown = z[_nearest(knots, compose.project(x, False))]
    query = z[_nearest(knots, compose.project(q, False))]
    rows = np.concatenate((shown[:, :, :4], query[:, None, :]), axis=1)
    paths = _paths(model, rows.reshape(-1, 4)).reshape(len(q), 7, -1)

    # Üç girdili damıtılmış ağın ağır kuyruklu kaybı ve oy ölçekleri.
    error = (paths[:, :-1] - shown[:, :, 4, None]) / .052
    score = np.log((1 + error**2 / 3)**-2 + .00065).sum(axis=1)
    result = paths[:, -1]
    index = _nearest(z, result)
    score -= np.log1p(((result - z[index]) / .090)**2)
    weights = np.exp((score - score.max(axis=1, keepdims=True)) / .65)
    votes = np.zeros((len(q), len(z)))
    np.add.at(votes, (np.arange(len(q))[:, None], index), weights)
    return knots[votes.argmax(axis=1)]


def predict(model, x, q):
    """Altı gösterim (N, 6, 10) ve soru (N, 8) alır, (N, 2) birim yön verir."""
    x, q = np.asarray(x, dtype=float), np.asarray(q, dtype=float)
    if x.shape != (len(q), 6, 10) or q.shape != (len(q), 8):
        raise ValueError('x (N, 6, 10), q (N, 8) biçiminde olmalı.')
    answer = np.ones((len(q), 2))
    for start in range(0, len(q), 32):
        batch = slice(start, start + 32)
        answer[batch, 0] = _vote(model, x[batch], q[batch])
    return answer / np.linalg.norm(answer, axis=1, keepdims=True)
