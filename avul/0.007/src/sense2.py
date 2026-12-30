from setup7 import *
import auditory
from percept import ridge_pred
def richer(src,frames,x,y):
    """Yalnız dondurulmuş kodlayıcılara aynı Bağlarca paketleri gider. Örnekler arası işlem yok."""
    m=p.load(src/'expert.npz')
    a=ridge_pred(p.load(src/'ridge0.npz'),x)
    b=ridge_pred(p.load(src/'ridge1.npz'),y)
    c=auditory.predict(p.load(src/'ear.npz'),frames)
    alpha=p.load(src/'blend.npz')['alpha']
    z=np.stack([a,b+alpha*(c-b)],axis=0)
    val=np.interp(z,m['z'],m['knots']).ravel()
    return n.unit(np.column_stack((val,np.ones_like(val)))).reshape(2,12,-1,2).astype('f')
def ready(src,k):
    raw=p.load(p.OUT/f'base/tam1/rev2/veri/b{k}.npz')
    fx=p.load(p.OUT/f'base/tam1/rev2/ara/f{k}.npz')
    return richer(src,raw['a'],fx['x'],fx['y'])
def fresh(src,k):
    raw=p.load(src/f'banks/b{k}.npz')
    x,y=p.senses._features(raw['v'],raw['a'])
    np.testing.assert_array_equal(p.senses._encode(x,y,64),np.load(src/f'banks/z{k}.npy'))
    np.save(src/f'banks/w{k}.npy',richer(src,raw['a'],x,y))
