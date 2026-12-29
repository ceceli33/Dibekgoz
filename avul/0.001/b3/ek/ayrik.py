import numpy as np
def fresh(s,j):
    # Her dört şekil için aynı j ile aynı alan, dönme, konum, en-boy çarpanı.
    rng=np.random.default_rng(61610000+int(j))
    shift=rng.uniform(-.035,.035,2)
    a=np.deg2rad(rng.uniform(-8,8) )
    stretch=rng.uniform(.96,1.04)
    area=int(rng.integers(1000,1313))
    iy,ix=np.indices((80,80))
    x=((ix+.5)/80-.5)*1.25-shift[0]
    y=(iy+.5)/80-.5-shift[1]
    u=(np.cos(a)*x+np.sin(a)*y)/stretch
    v=(-np.sin(a)*x+np.cos(a)*y)*stretch
    lo=np.minimum(abs(u),abs(v))
    hi=np.maximum(abs(u),abs(v))
    if s==0:q=u*u+v*v
    elif s==1:q=hi
    elif s==2:q=np.maximum(2*v,np.sqrt(3)*abs(u)-v)
    elif s==3:q=np.maximum(hi,lo/.36)
    else:raise ValueError(s)
    m=np.zeros(6400,'u1')
    m[np.argpartition(q.ravel(),area-1)[:area]]=1
    return m.reshape(80,80)
