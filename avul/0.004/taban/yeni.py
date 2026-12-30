"""Yerel doku kanallarını ve zaman tayfını aynı girişten ekle."""
from functools import lru_cache
import numpy as np
from kayit import bank
@lru_cache(maxsize=3)
def oku(k):
    import doku4,tini4,gorsel,ses4
    b=bank(k)
    x=doku4.features(gorsel.map32(b['v']))
    y=tini4.features(ses4.unpack(b['a']))
    assert len(x)==len(y) and np.isfinite(x).all() and np.isfinite(y).all()
    return dict(x=np.hstack([b['x'],x]),y=np.hstack([b['y'],y]))
