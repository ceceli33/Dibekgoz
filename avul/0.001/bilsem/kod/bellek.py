"""Bağlarca. Dört bitlik ölçülerin kodlanması ve çözülmesi."""
import numpy as np
def quant(x,b):
    if b==32: return x.astype('<f4')
    if not 1<=b<=8: raise ValueError('bits')
    return np.rint((np.clip(x,-1,1)+1)*(((1<<b)-1)/2)).astype(np.uint8)
def dequant(x,b):
    if b==32: return x.astype('f')
    return x.astype('f')*(2/((1<<b)-1))-1
def encode(x,b):
    q=quant(x,b)
    if b==32: return q.astype('<f4').tobytes()
    if b==4: return ((q[::2]<<4)|q[1::2]).tobytes()
    return np.packbits((q[:,None]>>np.arange(b-1,-1,-1))&1).tobytes()
def decode(data,b):
    if b==32: return np.frombuffer(data,'<f4').copy()
    t=np.unpackbits(np.frombuffer(data,np.uint8)).reshape(-1,b)
    return dequant(t@(1<<np.arange(b-1,-1,-1)),b)
