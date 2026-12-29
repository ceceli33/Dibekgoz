"""İlk kez görülen birleşimde duyum aktarımı. Üreteç ve modelin arayüzleri ayrıdır."""
from banka8 import np,prev
unit=prev.unit
class Aktar:
    def __init__(self,seed):
        # Yalnız açık kayıtların içerikleri, her alan için aynı tür uzaklık.
        # İki başlangıç alanı × (0,1,2,3 adımlık tüm yollar), alan seçimi yapılmaz.
        self.net=prev.MLP(np.random.default_rng(seed),80,18,10,1)
    def weights(self):return self.net.W
    def read(self,x,c,y,q,d,next_view=None,depth=3):
        x,c,y,q,d=map(unit,(x,c,y,q,d))
        def kern(a,b):
            dot=a@b.transpose(0,2,1)
            return np.exp(np.minimum(0,(dot-1)*np.float32(5.)))
        # Başlangıçlar ve geriye kalan her yol aynı biçimde üretilir.
        step=np.stack([kern(a,a) for a in [x,c,y]],1)
        step=step/np.maximum(1e-8,step.sum(-1,keepdims=True))
        g=np.stack([kern(q,x),kern(d,c)],axis=2)
        chain=[g]
        for j in range(3):
            g=(g[:,None]@step[:,:,None]).transpose(0,2,1,3,4).reshape(len(x),q.shape[1],-1,x.shape[1])
            chain.append(g if j<depth else np.zeros_like(g))
        f=np.concatenate(chain,axis=2).transpose(0,1,3,2)
        a=self.net.out(f,next_view is not None)[...,0]
        p=np.exp(a-a.max(-1,keepdims=True))
        p/=p.sum(-1,keepdims=True)
        pred=p@y
        if next_view is not None:
            delta=(pred-unit(next_view))@y.transpose(0,2,1)
            self.net.learn((p*(delta-(p*delta).sum(-1,keepdims=True)))[...,None]/a.size*a.shape[-1])
        return pred
    def fit(self,h,i):
        r=np.random.default_rng(24230000+i)
        for step in range(480):
            x,c,y,q,d,z,*_=world(r,h,64,1024,True)
            self.read(x,c,y,q,d,next_view=z)
def world(r,h,n,st,train,swap=False):
    # Eşlemeler her deneyimde sil baştan. Dört bağımsız görsel anahtar,
    # iki bağlam, her bağlamda iki ayrı sonuç ve görünmeyen iki grup.
    pool=r.random((n,16)).argsort(1)
    keys,contexts,values=pool[:,:4],pool[:,4:6],pool[:,6:10]
    rows=np.arange(n)[:,None]
    # 0 ve 1 her iki ortamda, 2 ve 3 yalnız ilkinde görülür.
    u=np.tile([0,0,1,1,2,2,3,3,0,0,1,1],(n,1))
    v=np.tile([0]*8+[1]*4,(n,1))
    order=r.random((n,12)).argsort(1)
    u,v=u[rows,order],v[rows,order]
    level=r.uniform(0,.22,(n,1)) if train else r.choice([0.,.1,.2],(n,1))
    faults=(r.random((n,12))<level)*r.integers(1,4,(n,12))
    link=(2*v+u%2+faults)%4
    # Aynı soru, aynı gürültü, yalnızca gizli ortaklığı tersleyen ikiz dünya.
    if swap:link=np.where(u>=2,link^1,link)
    query=r.random((n,2)).argsort(1)+2
    true=2+query%2
    if swap:true=2+1-query%2
    if train:
        # Eğitimde gizli sınıf/cevap kullanılmaz. Gelecek de bozulabilir.
        target=(true+(r.random((n,2))<level)*r.integers(1,4,(n,2)))%4
        styles=r.integers(st,size=(n,30))
    else:
        target=true
        styles=r.random((n,st)).argsort(1)
    x=h[keys[rows,u]*st+styles[:,:12]]
    c=h[contexts[rows,v]*st+styles[:,:12]]
    y=h[values[rows,link]*st+styles[:,12:24]]
    q=h[keys[rows,query]*st+styles[:,24:25]]
    d=h[contexts[:,1:2]*st+styles[:,25:26]]
    d=np.repeat(d,2,1)
    z=h[values[rows,target]*st+styles[:,26:27]] if train else None
    assert not ((u>=2)&(v==1)).any()
    if train:return x,c,y,q,d,z
    perm=r.random((n,4)).argsort(1)
    refs=h[values[rows,perm]*st+styles[:,27:31]]
    true=perm.argsort(1)[rows,true]
    return x,c,y,q,d,z,refs,true,level
