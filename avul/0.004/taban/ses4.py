"""Bağlarca. Sabit zaman ızgarası. Ton veya olay sınırı aramaz."""
import numpy as np
def packets(wave):
    w=np.rint(wave*32767).astype('<i2')
    rows=np.zeros((132,2000),'f'); rows[:4]=w.reshape(4,2000)
    # Aynı 4×2000 dönüştürücüyü 128 sabit zaman dilimine uygula
    idx=np.arange(8000); bins=idx*128//8000
    rows[bins+4,idx-(bins*8000+127)//128]=w
    e=np.abs(np.fft.rfft(rows,axis=1)[:,1:])**2
    a=np.log1p(e.reshape(-1,8,125).mean(axis=2)).reshape(-1,32)
    f=np.clip((a-a.mean(1,keepdims=True))/3.5,-1.,1.)
    q=np.rint((f+1)*7.5).astype('B')
    p=np.full((33,28),136,'B')
    p[:,12:]=(q[:,::2]<<4)|q[:,1::2]
    return p
def unpack(p):
    q=p[:,1:,12:]
    return np.stack((q>>4,q&15),axis=-1).reshape(len(p),128,8).astype('f')*(2/15)-1
