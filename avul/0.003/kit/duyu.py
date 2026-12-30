"""Bağlarca görme köprüsü. Eski modelden sadece görme etkinliğini okur."""
import hashlib
import importlib.util
import json
import operator
import os
from pathlib import Path
import sys
from functools import lru_cache

_A = Path(os.environ['AVUL001']).resolve()
_B = Path(os.environ['AVUL002']).resolve()
# 0.001/bilsem/kod da duyu.py içerir. Eski modüller kendi kodlayıcısını
# bağladıktan sonra bu köprünün adını ve arama yollarını geri yükle.
_paths = sys.path.copy()
_saved = sys.modules.pop('duyu', None)
_dt = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(_A/'b10/kod'))
    import kok10 as k
    if k.ROOT.resolve() != _A or k.t.b.a.ROOT.resolve() != _A:
        raise ImportError('Karışık 0.001 kökleri. Yeni bir Python süreci açın.')
    _spec = importlib.util.spec_from_file_location('_avul002_havuz', _B/'kit/havuz.py')
    _bank = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_bank)
finally:
    sys.path[:] = _paths
    sys.dont_write_bytecode = _dt
    if _saved is not None:
        sys.modules['duyu'] = _saved
    else:
        sys.modules.pop('duyu', None)

import numpy as np

def encode(i, pkt):
    """Tek kart veya kart dizisi. Son boyut 28 bayttan 32 etkinliğe geçer."""
    i = operator.index(i)
    if not 0 <= i < 12:
        raise ValueError('Başlangıç numarası 0 ile 11 arasında olmalı.')
    if isinstance(pkt, bytes):
        pkt = np.frombuffer(pkt, dtype='u1')
    x = np.asarray(pkt)
    if x.dtype != np.uint8 or x.shape[-1:] != (28,) or not (x[..., 12:] == 136).all():
        raise ValueError('Her görsel paket 28 bayt ve 16 nötr ses baytlı olmalı.')
    if not x.size:
        return np.empty((*x.shape[:-1],32), dtype='f')
    h = k.t.packet_h(i, x).astype('f', copy=False)
    if not np.isfinite(h).all():
        raise ValueError('Sonlu olmayan etkinlik.')
    return h

def rgb(pic):
    """80 × 80 RGB kart. Özgün 12 görsel bayta 16 nötr bayt ekler."""
    x = np.asarray(pic)
    if x.shape != (80,80,3):
        raise ValueError('80 × 80 piksellik RGB kart bekleniyor.')
    pkt = np.full(28, 136, dtype='u1')
    pkt[:12] = k.t.b.a.o.d.convert(x)[0]
    return pkt

@lru_cache(maxsize=1)
def _past():
    archive = _B/'kayit/havuz'
    saved = json.loads((archive/'4.json').read_text('utf-8'))
    ids = saved['id']
    pools = _bank.build(5, ids=ids)
    seen = set(_bank._history())
    for j, p in enumerate(pools):
        if j in (0,1,3,4):
            record = json.loads((archive/f'{j}.json').read_text('utf-8'))
            if record['id'] != ids[:j+1] or hashlib.sha256(p.tobytes()).hexdigest() != record['sha256']:
                raise ValueError(f'Geçmiş çizim havuzu farklı, {j}')
        group = k.t.b.a.codes(p)
        if len(group) != 512 or not group.isdisjoint(seen):
            raise ValueError('Geçmiş paketler çakışıyor.')
        seen.update(group)
    return frozenset(seen)

def past():
    """0.002 sonuna kadarki çizim paketlerinin bağımsız kopyası."""
    return set(_past())
