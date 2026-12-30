from pilot import *
def tr(t):
    i,k,cols,d,steps,extra=t
    j=params(k,cols,d)
    a=rows(0,k,cols,j)
    if extra:
        x,z=mixed(i,12288)
        w=np.column_stack((x,z))
        # Eğitimde benzer görüntüler arası daha zor karşılaştırmalar. Rastgele izdüşümler, etiket yok.
        key=a[z]@np.random.default_rng(5202+i).normal(size=(d,4))
        rank=key.argsort(0)
        r=np.random.default_rng(5233+i)
        def gen():
            while True:
                if r.random()<.7:
                    ix=r.integers(len(z)//8)
                    gr=r.integers(4)
                    sel=rank[ix*8:ix*8+len(z)//8,gr]
                    if len(sel)<128:sel=rank[-len(z)//8:,gr]
                    yield a[w[r.choice(sel,128)]]
                else:yield a[w[r.integers(len(w),size=128)]]
        p=yordam.fit(gen(),i,d,steps)
    else:p=yordam.fit(flow(i,a,12288),i,d,steps)
    out=calc(i,1,k,cols,j,p)
    eq=calc(i,3,k,cols,j,p)
    print(t,np.round(out,3),np.round(eq,3),flush=True)
    return dict(config=t,gelisim=out,esalan=eq)
if __name__=='__main__':
    tests=[(0,k,f,d,4000,ex) for k,f,d,ex in [(5,[1],160,0),(21,[1],160,0),(5,[1],64,0),(21,[1],64,0),(5,[1,3],128,1),(21,[1],128,1)]]
    with ProcessPoolExecutor(6) as pool:v=list(pool.map(tr,tests))
    evt(11,v[:2]);evt(12,v[2:4]);evt(13,v[4:])
