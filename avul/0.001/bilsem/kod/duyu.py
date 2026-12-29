"""Salt görsel/ses dönüşümü. Görme işlemi RGB dışında hiçbir kart bilgisi almaz."""
from pathlib import Path
import hashlib
import numpy as np
import bellek as b
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'veri'
PAL=np.array([[241,92,92],[92,151,241],[87,201,112],[243,212,83]],np.float32)
SILENT=np.zeros(8000,dtype='<i2')

def encode_batch(f,bits):
    n=len(f)
    out=np.frombuffer(b.encode(f.ravel(),bits),dtype='u1').reshape(n,-1)
    return out

def decode_batch(z,bits):
    n=len(z)
    return b.decode(z.tobytes(),bits).reshape(n,-1).astype('f')
