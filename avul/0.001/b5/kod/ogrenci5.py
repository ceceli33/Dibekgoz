"""Öğrencinin girişi yalnızca açık duyusal etkinlikler ve soru düzenidir.
Testte erişim anahtarları, kamera, hedef, geri bildirim ve güncelleme yok.
"""
import numpy as np
R=np.array([0,1,2,3,3,3,3])
D=7
EXTRA=14
def unit(h):
    return h/np.maximum(1.e-6,np.sqrt((h*h).sum(-1,keepdims=True)))
def sq(h):
    return (h*h).sum(-1)
def features(m,n):
    # Her rol için diğer kartlarla olan benzerlikler. Son dört konum eşdeğer.
    dots=m@m.transpose(0,2,1)
    norms=sq(m)
    one=np.broadcast_to(np.eye(4,dtype='f')[R],(*n.shape,4))
    peers=np.sort(dots[:,:,3:],axis=-1)
    dispersion=1-norms
    whole=np.broadcast_to(dispersion.mean(1,keepdims=True),n.shape)
    return np.concatenate((one,2*dots[:,:,:3],2*peers,
            np.stack([norms,whole*3,1/n.astype('f'),np.log(n.astype('f'))],-1)),axis=-1)
def slot_features(h,m,n):
    # Aynı öğrenici her açık kayda ayrı uygulanır. Sıra ve görüntü kimliği yok.
    a,b,t,d=h.shape
    p=(h.reshape(a,b*t,d)@m.transpose(0,2,1)).reshape(a,b,t,b)
    same=(h*m[:,:,None]).sum(-1)
    one=np.broadcast_to(np.eye(4,dtype='f')[R][:,None,:],(a,b,t,4))
    return np.concatenate((one,p[...,:3],np.sort(p[...,3:],axis=-1),
           np.stack([same,same-sq(m)[:,:,None],np.broadcast_to((1/n.astype('f'))[:,:,None],same.shape)],-1)),axis=-1)
def sparse(s,valid):
    # Öklid simpleks izdüşümü. Ağırlıklar toplamı 1 ve bazıları tam 0 olabilir.
    u=np.where(valid,s,-1.e6)
    sort=-np.sort(-u,axis=2)
    j=np.arange(1,u.shape[2]+1,dtype='f')
    cut=((np.cumsum(sort,axis=-1)-1)/j).max(-1,keepdims=True)
    return np.maximum(0,u-cut)
class MLP:
    def __init__(self,r,n,h,k,dim):
        def layer(i,j):
            return [(r.standard_normal((i,j))/i**.5).astype('f'),np.zeros(j,'f')]
        self.W=layer(n,h)+layer(h,k)+layer(k,dim)
        self.first=[np.zeros_like(a) for a in self.W]
        self.second=[a.copy() for a in self.first]
        self.step=0
    def out(self,x,save=False):
        a,b,c,d,e,f=self.W
        q=x.reshape(-1,x.shape[-1])
        p=np.tanh(q@a+b)
        t=np.tanh(p@c+d)
        if save:self.cache=q,p,t
        return (t@e+f).reshape(*x.shape[:-1],-1)
    def learn(self,delta):
        q,p,t=self.cache
        a,b,c,d,e,f=self.W
        dy=delta.reshape(-1,len(f))
        dt=(dy@e.T)*(1-t*t)
        dp=(dt@c.T)*(1-p*p)
        self.step+=1
        lr=.004 if self.step<=320 else .001
        for w,m,v,g in zip(self.W,self.first,self.second,(q.T@dp,dp.sum(0),p.T@dt,dt.sum(0),t.T@dy,dy.sum(0))):
            m*=.9
            m+=.1*g
            v*=.999
            v+=.001*g*g
            w-=lr*(m/(1-.9**self.step))/(np.sqrt(v/(1-.999**self.step))+1.e-7)
class Student:
    def __init__(self,i):
        r=np.random.default_rng(15400100+i)
        self.read=MLP(r,15,40,24,3)
        self.mem=MLP(r,14,20,12,1)
    def params(self):
        return self.read.W+self.mem.W
    def update(self,h,x,n):
        # h, x, açık önek ile birlikte sadece öğrenme hedeflerini hazırlamak üzere
        # sonraki iki çekimi içerir. Ağın ileri hesabına yalnız önek girer.
        a,b=n.shape
        valid=np.arange(D)<n[:,:,None]
        h0=h[:,:,:D]*valid[...,None]
        z=n[:,:,None].astype('f')
        m=h0.sum(2)/z
        v=(x[:,:,:D]*valid[...,None]).sum(2)/z
        pred=self.read.out(features(m,n),True)
        score=self.mem.out(slot_features(h0,m,n),True)[...,0]
        w=sparse(score,valid)
        pooled=(w[...,None]*h0).sum(2)
        # İlk kez burada sonraki çekimler açılır. Hiçbir ödül veya sınıf yok.
        i,j=np.indices(n.shape)
        first=h[i,j,n]
        last=h[i,j,n+1]
        future=x[i,j,n]
        changed=(m*z+first)/(z+1.)
        gain=sq(m-last)-sq(changed-last)
        err=sq(m-first)
        # İki skalerin kare hatası ve sonraki 24 görsel bileşenin kare hatası.
        diff=pred[:,:,2:]*v-future
        delta=np.stack([pred[:,:,0]-gain*3,pred[:,:,1]-err,
                        (diff*v).sum(-1)/4.],-1)
        self.read.learn(delta/n.size)
        # Seyrek karışımın sonraki duyusal etkinliğe uzaklığını en aza indir.
        g=(h0*(pooled-first)[:,:,None]).sum(-1)
        active=w>0
        grad=active*(g-(g*active).sum(-1,keepdims=True)/active.sum(-1,keepdims=True))
        self.mem.learn((grad/n.size).astype('f'))
        return [(v*future).sum(dtype='d'),(v*v).sum(dtype='d'),sq(diff).mean(),sq(pooled-first).mean(),(delta[:,:,:2]**2).mean()]
    def ask(self,m,n):
        y=self.read.out(features(m,n))
        # Sonraki bakışın beklenen kazancını sıfır kazançlı duruşla karşılaştır.
        score=np.where(n<D,y[:,:,0]/3,-np.inf)
        j=score.argmax(1)
        go=score.max(1)>0
        return j,go,y
    def mix(self,h,n):
        t=h.shape[2]
        valid=np.arange(t)<n[:,:,None]
        assert not (h[~valid]!=0).any()
        m=h.sum(2)/n[:,:,None].astype('f')
        s=self.mem.out(slot_features(h,m,n))[...,0]
        return sparse(s,valid)
def answer(net,mem,w):
    # Donmuş W, her kartın ayrı paketlerini ağırlıkla toplar.
    _,_,g,l,u,c,v,d0,q=net.W
    left,right=R[:,None],R[None,:]
    avg=(mem*w[...,None]).sum(2)
    glob=np.einsum('nijd,ijd->nd',avg[:,:,None]*avg[:,None],g[left,right])
    shared=np.tanh(glob@u+c)
    each=np.zeros_like(avg)
    for t in range(mem.shape[2]):
        loc=np.einsum('nijd,ijd->nid',mem[:,:,t,None,:]*avg[:,None],l[left,right])
        each+=np.tanh(loc@v+d0)*w[:,:,t,None]
    return ((each*shared[:,None])@q)[:,3:].argmax(1).astype('u1')
