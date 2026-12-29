"""AVUL 0.002. Yeni çizimlerin tek kabul ölçüsü bayt düzeyinde ayrıklık."""
from functools import lru_cache
import operator
import kok10 as k
import numpy as np

_a = k.t.b.a


@lru_cache(maxsize=1)
def _history():
    # REV7'nin ön eğitim, REV2…6 ve REV7, REV8'den önceki kayıtları.
    seen = k.t.b.history()
    digits = np.load(k.ROOT/'b2/girdi/rakam.npy', allow_pickle=False)
    neutral = np.full(digits.shape[:-1]+(28,), 136, dtype='u1')
    neutral[..., :12] = digits
    seen.update(_a.codes(neutral))
    paths = ['b8/girdi.npz'] + [f'b9/b{i}.npz' for i in range(8)]
    paths += [f'b10/g{i}.npz' for i in range(5)]
    for path in paths:
        with np.load(k.ROOT/path, allow_pickle=False) as archive:
            seen.update(_a.codes(archive['pkt']))
    return frozenset(seen)



# Geliştirme havuzunda sırayla kabul edilen ilk 32 tohum.
_DEV = (72000328, 72000511, 72000612, 72000847, 72001143, 72001271, 72001804,
        72002256, 72002288, 72002676, 72003340, 72003387, 72005306, 72006204,
        72006630, 72007070, 72007650, 72008037, 72008184, 72008331, 72008439,
        72008461, 72009187, 72009404, 72009608, 72010144, 72010297, 72010636,
        72011209, 72012146, 72012304, 72012362)


@lru_cache(maxsize=16)
def _pool(index, replay):
    used = set(_history())
    for previous in range(index):
        prev_ids = replay[:previous+1] if replay else ((_DEV,) if previous == 0 else ())
        used.update(_a.codes(_pool(previous, prev_ids)[0]))
    pieces, accepted, fresh = [], [], set()
    start = 72_000_000 + 500_000*index
    candidates = replay[index] if replay else range(start, start+500_000)
    if replay and not (len(candidates)==32 and list(candidates)==sorted(set(candidates))
                       and start <= candidates[0] <= candidates[-1] < start+500_000):
        raise ValueError('Geçersiz çizim numaraları.')
    for j in candidates:
        block = _a.style(j, used)
        if block is None:
            continue
        codes = _a.codes(block)
        if len(codes) != 16 or not codes.isdisjoint(used):
            continue
        pieces.append(block)
        accepted.append(j)
        fresh.update(codes)
        used.update(codes)
        if len(accepted) == 32:
            break
    if len(accepted) != 32:
        raise RuntimeError('32 ayrık çizim bulunamadı.')
    raw = np.stack(pieces, axis=2)
    _a.validate(raw, np.array(accepted))
    assert fresh == _a.codes(raw) and len(fresh) == 512
    raw.setflags(write=False)
    return raw, tuple(accepted)


def _count(n):
    if isinstance(n, (bool, np.bool_)) or not 1 <= operator.index(n) <= 6:
        raise ValueError('Havuz sayısı 1 ile 6 arasında olmalı.')
    return operator.index(n)


def ids(n):
    """İlk n havuzun yalnızca çizim numaralarını listeler."""
    return [list(_pool(j, (_DEV,) if j == 0 else ())[1]) for j in range(_count(n))]


def build(n, ids=None):
    """İlk n havuzu üretir. Her çağrı bağımsız kopyalar döndürür."""
    n = _count(n)
    if ids is not None and len(ids) != n:
        raise ValueError('Numara listesi havuz sayısıyla uyuşmuyor.')
    replay = tuple(tuple(map(operator.index, row)) for row in ids) if ids is not None else ()
    seen = set(_history())
    result = []
    for j in range(n):
        indices = replay[:j+1] if replay else ((_DEV,) if j == 0 else ())
        packet = _pool(j, indices)[0].copy()
        codes = _a.codes(packet)
        assert packet.shape == (4,4,32,28)
        assert len(codes) == 512 and codes.isdisjoint(seen)
        seen.update(codes)
        result.append(packet)
    return result
