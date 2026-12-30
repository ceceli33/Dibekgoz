from uyum import *
def reward(y,z):
    # Eşzamanlı diğer duyusal gözlemler arasından hedefin aldığı log olasılık.
    u=unit(y).reshape(-1,128,y.shape[-1])
    v=unit(z).reshape(-1,128,z.shape[-1])
    r=(u@v.transpose(0,2,1))*10.
    return (r.diagonal(axis1=1,axis2=2)-np.log(np.exp(r).sum(-1))).ravel()
def trainroute(i,p,h,a,w):
    x,z=mixed(i,2048,2)
    # Bu ayrı akışta eksik panolar da sunulur. Yardım ihtiyacını model öğrenir.
    y,cache=oldpred(p,h,x)
    f=istek2.features(h[x],y,cache)
    t=predict(w,a,x)
    g=reward(t,a[z]@w[0])-reward(y,h[z])
    return risk.fit(f,g,i+32880)
def components(t,force=False):
    i,k,cols,d,steps,aug=t
    name=keyof(t)
    if not force and (C/f'{name}.npz').is_file():
        j0,j1,*w=load(name)
        j=[j0,j1]
    else:
        j,w=training(*t)
    p,oa=oldg(i);h=oldh(i,0)
    a=rows(0,k,cols,j)
    gate=trainroute(i,p,h,a,w)
    ask=auxfit(i,p,h)
    return [*j,*w,*gate,*ask]
class Net:
    def __init__(self,t,param,s):
        i,k,cols,d,steps,aug=t
        self.h=oldh(i,s)
        self.p,self.oa=oldg(i)
        self.w=param[2:9];self.gate=param[9:14];self.ask=param[14:]
        self.new=rows(s,k,cols,param[:2])
        self.b=unit(self.new@self.w[0])
        self.k=k
    def first(self,x):
        y,cache=uzay.forward(self.p,x)
        f=istek2.features(x,y,cache)
        return y,risk.predict(self.gate,f),risk.predict(self.ask,f)
    def more(self,x):
        return yordam.forward(self.w,x)[0]
    def infer(self,x,cost):
        # Çevre, doku etkinliklerini yalnız talep edilen panolarda modele iletir.
        y0,value,ask=self.first(self.h[x])
        take=value>cost
        y1=np.zeros((len(x),self.b.shape[1]),'f')
        if take.any():y1[take]=self.more(self.new[x[take]])
        return y0,y1,take,ask
    def grade(self,res,ref,pos):
        # Dış puanlayıcı. Her öğrencinin yalnız seçtiği tahmin karşılaştırılır.
        y,t,take,_=res
        hit=np.zeros(len(y),bool)
        if take.any():hit[take]=correct(t[take],self.b[ref[take]],pos[take])
        if (~take).any():hit[~take]=correct(y[~take],self.h[ref[~take]],pos[~take])
        return hit
    def run(self,x,ref,pos,cost):
        pred=self.infer(x,cost)
        return self.grade(pred,ref,pos),pred
def devgate(t):
    a=components(t)
    store('mix'+keyof(t),a)
    net=Net(t,a,1)
    g=[]
    for j in range(1,8):
        x,z,ref,pos=pano(0,1,j,512)
        y,t1,u=net.first(net.h[x])
        y1=net.more(net.new[x])
        g.append([float(t1.mean()),[float((t1>c).mean()) for c in [0,.1,.25,.5]],
          [float(net.grade((y,y1,t1>c,u),ref,pos).mean()) for c in [0,.1,.25,.5]]])
    return g
COSTS=[.05,.09,.11,.13,.15,.17,.19,.21,.23,.25]
def req(i):
    p,oa=oldg(i);h=oldh(i,1)
    a=auxfit(i,p,oldh(i,0))
    x,z,ref,pos=pano(i,1,8,512)
    v=extra(x,1)
    y,cache=oldpred(p,h,v)
    s=auxscore(a,y,cache)
    y1=oldpred(p,h,extra(x,3))[0]
    first=correct(y,h[ref],pos)
    last=correct(y1,h[ref],pos)
    out=[]
    for mask in [istek.decide(oa,y)]+[s>u for u in COSTS]:
        final=np.where(mask,last,first)
        out.append([mask.mean(),final[~first].mean(),final.mean(),(first&~final).mean(),final.mean()-first.mean()-mask.mean()*(last.mean()-first.mean())])
    return out
def pilot2():
    h=read(S/'14.json')+read(S/'15.json')
    conf=[r['t'] for r in h]
    with ProcessPoolExecutor(5) as pool:
        gate=list(pool.map(devgate,conf))
        evt(16,dict(t=conf,karar=gate))
        allo=np.array(list(pool.map(req,range(12))))
        evt(17,dict(tutar=['eski']+COSTS,egri=allo.mean(0)))
if __name__=='__main__':pilot2()
