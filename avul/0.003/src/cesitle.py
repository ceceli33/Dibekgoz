"""Yalnız ortamda eğitim çeşitlendirmesi. Farklı ölçek ve serbest konum."""
from veri import *
def draw(cat,style):
    if cat<16:return cizim.draw('kart',cat,style)
    r=np.random.default_rng([531,style])
    # Önce rastgele yarıçap ve konum dizisi. Daireler ayrı kalır.
    for restart in range(80):
        objects=[]
        scale=r.uniform(5,16)
        for j in range(120):
            rad=r.uniform(.76,1.2)*scale
            u,v=r.uniform(rad+1,79-rad,2)
            if all((u-x)**2+(v-y)**2>(rad+old+2.5)**2 for x,y,old in objects):
                objects.append((u,v,rad))
                if len(objects)==cat-15:
                    img=np.full((80,80,3),192,dtype='u1')
                    b,a=np.ogrid[:80,:80]
                    for x,y,d in objects:img[(a-x)**2+(b-y)**2<=d*d]=0
                    return img
    raise RuntimeError('Örtüşme')
def work(t):return bakis.paketler(draw(*t))
def extra_pool():
    used=old()
    for j in range(4):used.update(map(bytes,np.load(C/f'b{j}.npy')[:,:,0].reshape(-1,28)))
    todo=[]
    for cat in range(24):
        start=len(todo)
        for i in range(5000):
            q=(cat,210000000+10000*cat+i)
            z=bytes(duyu.rgb(draw(*q)))
            if z in used:continue
            used.add(z)
            todo.append(q)
            if len(todo)-start==96:break
        assert len(todo)-start==96
    with ProcessPoolExecutor(6) as p:
        a=np.stack(list(p.map(work,todo,chunksize=8))).reshape(24,96,21,28)
    assert a.dtype=='u1' and (a[...,12:]==136).all()
    np.save(C/'b8.npy',a);save(C/'b8.json',todo)
    from gorme import batch
    batch([8])
if __name__=='__main__':extra_pool()
