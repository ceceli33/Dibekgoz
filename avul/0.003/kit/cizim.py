"""AVUL 0.003 · geometrik uyaranlar. Çıktı yalnız 80 × 80 RGB pikselleridir."""
from operator import index
from functools import lru_cache
import numpy as np

# 0.001 bilsem/kod/duyu.py içindeki PAL sırası
PAL = ((241,92,92), (92,151,241), (87,201,112), (243,212,83))
_X = ((np.arange(80) + .5) / 80 - .5)[None,:] * 1.25
_Y = ((np.arange(80) + .5) / 80 - .5)[:,None]

@lru_cache(maxsize=96)
def _shape(shape, style):
    # Aynı stilde alan, konum, açı ve gerilme dört şekil ve renk için ortak.
    rng = np.random.default_rng([style, 300301])
    dx, dy = rng.uniform(-.067, .067, 2)
    angle = np.deg2rad(rng.uniform(-15,15))
    ratio = rng.uniform(.91, 1.09)
    area = int(rng.integers(820, 1473))
    c, s = np.cos(angle), np.sin(angle)
    u = (c * (_X-dx) + s * (_Y-dy)) / ratio
    v = (-s * (_X-dx) + c * (_Y-dy)) * ratio
    if shape == 0:
        q = u*u + v*v
    elif shape == 1:
        q = np.maximum(abs(u), abs(v))
    elif shape == 2:
        q = np.maximum(2*v, np.sqrt(3.)*abs(u)-v)
    else:
        q = np.maximum(np.maximum(abs(u), abs(v)), np.minimum(abs(u), abs(v))/.36)
    return np.argpartition(q.ravel(), area-1)[:area]

@lru_cache(maxsize=96)
def _disks(style):
    # Çağrıların sonuçları birbirini etkilemez. Dokuz hücrenin sırası rastgele.
    rng = np.random.default_rng([style, 300302])
    radius = int(rng.integers(5, 10))
    cell = rng.permutation(9)
    centers = 14 + 26*np.column_stack((cell//3, cell%3))
    centers += rng.integers(radius-12, 13-radius, size=(9,2))
    v, u = np.mgrid[-radius:radius+1, -radius:radius+1]
    keep = v*v + u*u <= radius*radius
    return (80*centers[:,0]+centers[:,1])[:,None]+(80*v[keep]+u[keep])[None,:]

def draw(kind, value, style):
    """kart için değer = 4 × renk + şekil, adet için değer = daire sayısı − 1."""
    value, style = index(value), index(style)
    if style < 0:
        raise ValueError('Stil negatif olamaz.')
    if kind == 'kart' and 0 <= value < 16:
        image = np.empty((6400,3),'u1')
        image[:] = PAL[value//4]
        image[_shape(value%4,style)] = 0
    elif kind == 'adet' and 0 <= value < 8:
        image = np.full((6400,3),192,'u1')
        image[_disks(style)[:value+1]] = 0
    else:
        raise ValueError('Geçersiz tür veya değer.')
    return image.reshape(80,80,3)
