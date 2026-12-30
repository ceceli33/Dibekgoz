from ortak42 import *
import dunya42,ogren42
def deneme(j):return oku('ara/p%d.npz'%j)
def eval10(v,b,p,m,seed,alt=None):
    out=[]
    for i in range(2):
        x,c,t=ortam.match(b,i,seed+i)
        out.append(ortam.score(x,c,t))
    for k in range(3,11):
        x,c,t,_=ortam.test(v,k,seed+k)
        y=ogren42.predict(p,x,m) if alt is None else alt(x)
        out.append(ortam.score(y,c,t))
    return np.stack(out)
def tek(i,cfg):
    j,m,kind,steps=cfg
    p=deneme(j)
    x,y=dunya42.train(code(j,p,0),7201,kind)
    q=ogren42.fit(x,y,m,7202,steps)
    np.savez('ara/q%d.npz'%i,**q)
    a=eval10(code(j,p,1),code(j,p,2),q,m,72300)
    np.savez('sonuc/d%d.npz'%i,ana=a)
    return oran(a)
def blok(i,cs,w=3):
    with ProcessPoolExecutor(w) as pool:
        for k,s in enumerate(pool.map(tek,range(i,i+len(cs)),cs),i):
            rec(k,'Geliştirme. Gelecek duyusal gözlemi kestirme',ayar=cs[k-i],puan=s,marj=(s-bar).min(),ortalama=s.mean())
            print(k,cs[k-i],s.round(2),flush=True)
def sec(l):
    return max(l,key=lambda i:(val(i)['marj'],val(i)['ortalama'],-i))
if __name__=='__main__':
    j,l,n=sirala()[:3]
    blok(16,[(j,'mlp',0,1200),(l,'mlp',0,1200),(n,'mlp',0,1200),(j,'mlp',1,1800),(j,'mlp',2,1800)])
