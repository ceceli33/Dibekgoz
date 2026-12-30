from akis import *
import gel,yordam
def params(k,cols,d):
    return proj(apply(features(0,k),cols),d,.98)
def rows(s,k,cols,j):
    a=emb(apply(features(s,k),cols),j)
    return pad(a,s).astype('f')
def flow(i,A,n=6144):
    x,z=mixed(i,n)
    w=np.column_stack((x,z))
    r=np.random.default_rng(428019+i)
    while True:yield A[w[r.integers(len(w),size=128)]]
def fit(i,k,cols,d,steps):
    j=params(k,cols,d)
    a=rows(0,k,cols,j)
    p=yordam.fit(flow(i,a),i,d,steps)
    return j,p
def predict(p,a,x):
    return yordam.forward(p,a[x])[0]
def calc(i,s,k,cols,j,p):
    a=rows(s,k,cols,j)
    b=unit(a@p[0])
    out=[]
    for g,tip in ([(g,0) for g in range(1,8)]+[(4,10),(4,11)] if s!=3 else [(4,t) for t in (0,10,11)]):
        x,z,ref,pos=pano(i,s,g,512,tip)
        y=predict(p,a,x)
        out.append(float(correct(y,b[ref],pos).mean()))
    return out
def trial(t):
    i,k,cols,d,steps=t
    j,p=fit(*t)
    out=calc(i,1,k,cols,j,p)
    eq=calc(i,3,k,cols,j,p)
    print(t,np.round(out,3),np.round(eq,3),flush=True)
    return dict(config=t,gelisim=out,esalan=eq)
def reg():
    k,cols,d=5,[1],32
    j=params(k,cols,d)
    a=rows(0,k,cols,j)
    b=rows(1,k,cols,j)
    x,z=mixed(0)
    p=gel.fit(a[x].reshape(len(x),-1),a[z],112,1350)
    acc=[]
    for g in range(1,8):
        u,_,o,t=pano(0,1,g,512)
        y=gel.predict(p,b[u].reshape(len(u),-1))
        acc.append(correct(y,unit(b[o]),t).mean())
    evt(6,dict(gelisim=acc))
if __name__=='__main__':
    reg()
    tests=[(0,k,cols,64,1550) for k,cols in [(1,[1]),(5,[1]),(21,[1]),(21,[2]),(5,[3]),(21,[1,3])]]
    with ProcessPoolExecutor(5) as pool:
        res=list(pool.map(trial,tests))
    evt(7,res[0])
    evt(8,res[1])
    evt(9,res[2])
    evt(10,res[3:])
